from __future__ import annotations

# Standard library imports
import fcntl
import json
import os
import re
import time
from contextlib import contextmanager
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Iterator, List, Optional, Pattern, Tuple

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.throttle.models.throttle_state import ThrottleState
from bootstrap_harness.throttle.models.waiting_agent import WaitingAgent


class ThrottleStateFile:
    """The shared state of the API throttle: its folder, its lock, its state file and the waiting agents (TKT-35).

    Attributes:
        FOLDER_ENV (str): The variable that names the throttle's folder in place of git's (the tests set it).
        SUBFOLDER (str): The folder of the throttle under the owner's folder of the machine's state.
        MACHINE_ENV (str): The variable that names the state folder of the user's account (the XDG base directory).
        MACHINE_FALLBACK (Tuple[str, str]): The state folder under the home folder, when that variable is unusable.
        OWNER (str): The folder of the engine's own state under the account's state folder.
        LOCK (str): The file whose ``flock`` lets one process at a time read and change the state.
        STATE (str): The state file.
        WAITING_PREFIX (str): The start of the name of the file a waiting hook writes.
        WAITING_PATTERN (Pattern[str]): A waiting file's name, with its process.
        repository (CheckRepository): Finds git's common directory.
        folder (Optional[Path]): The folder, when given.
        logger (Logger): Logger instance.

    Notes:
        - **Every session of the machine shares one folder**, whatever its repository: ``$XDG_STATE_HOME/hscaffold/
          throttle/``, else ``~/.local/state/hscaffold/throttle/``. A folder given, or ``HS_THROTTLE_DIR``, wins.
        - A root in no git repository has no throttle: the throttle stays off there.
        - The state changes only under the ``flock`` of ``state.lock``, which the kernel releases when its process
          ends, killed or not; the file is written to a temporary file then renamed, so a reader never sees half of it.
        - A waiting hook writes ``waiting-<pid>.json``: who waits, since when and why. The report reads them, and the
          files of processes that ended are removed by the next reader.
    """

    FOLDER_ENV: ClassVar[str] = "HS_THROTTLE_DIR"
    SUBFOLDER: ClassVar[str] = "throttle"
    LOCK: ClassVar[str] = "state.lock"
    STATE: ClassVar[str] = "state.json"
    MACHINE_ENV: ClassVar[str] = "XDG_STATE_HOME"
    MACHINE_FALLBACK: ClassVar[Tuple[str, str]] = (".local", "state")
    OWNER: ClassVar[str] = "hscaffold"
    WAITING_PREFIX: ClassVar[str] = "waiting-"
    WAITING_PATTERN: ClassVar[Pattern[str]] = re.compile(r"waiting-(\d+)\.json")

    def __init__(
        self,
        folder: Optional[Path] = None,
        repository: Optional[CheckRepository] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the state file.

        Args:
            folder (Optional[Path]): The throttle's folder. Defaults to ``HS_THROTTLE_DIR``, else the machine's.
            repository (Optional[CheckRepository]): Finds git's common directory. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        named = os.environ.get(self.FOLDER_ENV, "").strip()
        self.folder = folder if folder else (Path(named) if named else None)
        self.repository = repository if repository else CheckRepository()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _alive(self, pid: int) -> bool:
        """Return whether a process runs.

        Args:
            pid (int): The process.

        Returns:
            bool: True when it exists, or belongs to another user.
        """
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True

    def _number(self, value: JsonTypes.Value, default: float = 0.0) -> float:
        """Return a number read from the state file, or ``default`` when it is none.

        Args:
            value (JsonTypes.Value): The value read.
            default (float): The value for anything that is not a number.

        Returns:
            float: The number.
        """
        return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else default

    ############################
    # Publicly Exposed Methods #
    ############################

    def machine_folder(self) -> Path:
        """Return the throttle's folder of the user's account, shared by every repository of the machine.

        Returns:
            Path: ``$XDG_STATE_HOME/hscaffold/throttle`` when that variable is absolute, else under ``~/.local/state``.
        """
        named = os.environ.get(self.MACHINE_ENV, "").strip()
        if named and Path(named).is_absolute():
            return Path(named) / self.OWNER / self.SUBFOLDER
        return Path.home().joinpath(*self.MACHINE_FALLBACK) / self.OWNER / self.SUBFOLDER

    def repository_id(self, root: Path) -> str:
        """Return the identity a repository publishes its settings under: its resolved git common directory.

        Args:
            root (Path): A checkout, a sub-folder of one or a worktree.

        Returns:
            str: The resolved common directory, or the resolved root outside a repository.
        """
        common = self.repository.common_dir(root)
        return str((common if common is not None else root).resolve())

    def location(self, root: Path, make: bool = True) -> Optional[Path]:
        """Return the throttle's folder for a checkout, made if it is missing and ``make`` asks for it.

        Args:
            root (Path): The checkout the session works in.
            make (bool): Whether to make the folder: a reader, such as the report, makes nothing.

        Returns:
            Optional[Path]: The folder, or None outside a repository.
        """
        folder = self.folder
        if folder is None:
            if self.repository.common_dir(root) is None:
                self.logger.warning("No git common directory for %s: the API throttle is off there.", root)
                return None
            folder = self.machine_folder()
        if make:
            folder.mkdir(parents=True, exist_ok=True)
        return folder

    @contextmanager
    def locked(self, folder: Path) -> Iterator[None]:
        """Hold the lock of the state while the caller reads and changes it.

        Args:
            folder (Path): The throttle's folder.

        Yields:
            None: Once the lock is held.
        """
        with (folder / self.LOCK).open("a+", encoding="utf-8") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            self.logger.debug("Took the lock of the throttle's state in %s.", folder)
            try:
                yield
            finally:
                fcntl.flock(handle, fcntl.LOCK_UN)

    def read(self, folder: Path) -> ThrottleState:
        """Return the state, empty when the file is missing or unreadable.

        Args:
            folder (Path): The throttle's folder.

        Returns:
            ThrottleState: The state.
        """
        try:
            loaded = json.loads((folder / self.STATE).read_text(encoding="utf-8"))
        except FileNotFoundError:
            self.logger.debug("No throttle state in %s yet.", folder)
            return ThrottleState()
        except (OSError, ValueError) as error:
            self.logger.warning("The throttle state of %s cannot be read: %s.", folder, type(error).__name__)
            return ThrottleState()
        if not isinstance(loaded, dict):
            self.logger.warning("The throttle state of %s is no JSON object: it starts again empty.", folder)
            return ThrottleState()
        starts = loaded.get("starts")
        return ThrottleState(
            starts=tuple(self._number(at) for at in starts) if isinstance(starts, list) else (),
            cooldown_until=self._number(loaded.get("cooldown_until")),
            backoff_s=self._number(loaded.get("backoff_s")),
            signal_at=self._number(loaded.get("signal_at")),
            signal_error=str(loaded.get("signal_error") or ""),
            signal_agent=str(loaded.get("signal_agent") or ""),
            signal_delay_s=self._number(loaded.get("signal_delay_s")),
        )

    def write(self, folder: Path, state: ThrottleState) -> None:
        """Write the state at once: a temporary file, then renamed over the state file.

        Args:
            folder (Path): The throttle's folder.
            state (ThrottleState): The state.
        """
        data = {
            "starts": list(state.starts),
            "cooldown_until": state.cooldown_until,
            "backoff_s": state.backoff_s,
            "signal_at": state.signal_at,
            "signal_error": state.signal_error,
            "signal_agent": state.signal_agent,
            "signal_delay_s": state.signal_delay_s,
        }
        temporary = folder / f"{self.STATE}.{os.getpid()}.tmp"
        temporary.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        os.replace(temporary, folder / self.STATE)
        self.logger.debug("Wrote the throttle state of %s: %d recent starts.", folder, len(state.starts))

    def mark_waiting(self, folder: Path, agent: str, since: float, reason: str) -> None:
        """Write, or write again, the waiting file of this process: who waits, since when and why.

        Args:
            folder (Path): The throttle's folder.
            agent (str): The agent, as ``<agent type> <agent id>``.
            since (float): When it began to wait, in seconds since the epoch.
            reason (str): Why it waits.
        """
        path = folder / f"{self.WAITING_PREFIX}{os.getpid()}.json"
        path.write_text(json.dumps({"agent": agent, "since": since, "reason": reason}) + "\n", encoding="utf-8")
        self.logger.debug("%s waits for the throttle: %s.", agent, reason)

    def clear_waiting(self, folder: Path) -> None:
        """Remove the waiting file of this process.

        Args:
            folder (Path): The throttle's folder.
        """
        (folder / f"{self.WAITING_PREFIX}{os.getpid()}.json").unlink(missing_ok=True)

    def waiting(self, folder: Path) -> List[WaitingAgent]:
        """Return the agents that wait for the throttle, oldest first, removing the files of ended processes.

        Args:
            folder (Path): The throttle's folder.

        Returns:
            List[WaitingAgent]: The waiting agents.
        """
        found: List[WaitingAgent] = []
        for path in folder.glob(f"{self.WAITING_PREFIX}*.json"):
            match = self.WAITING_PATTERN.fullmatch(path.name)
            if match is None:
                continue
            pid = int(match.group(1))
            if not self._alive(pid):
                path.unlink(missing_ok=True)
                self.logger.debug("Removed the waiting file of the ended process %d.", pid)
                continue
            try:
                loaded = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                self.logger.debug("The waiting file %s cannot be read: it is being written.", path.name)
                continue
            if isinstance(loaded, dict):
                since = self._number(loaded.get("since"), time.time())
                found.append(WaitingAgent(pid, str(loaded.get("agent", "")), since, str(loaded.get("reason", ""))))
        self.logger.debug("%d agents wait for the throttle in %s.", len(found), folder)
        return sorted(found, key=lambda agent: agent.since)
