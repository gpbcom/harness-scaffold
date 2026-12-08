from __future__ import annotations

# Standard library imports
import fcntl
import json
import os
import signal
import subprocess
import sys
import time
from logging import Logger, getLogger
from pathlib import Path
from types import FrameType
from typing import ClassVar, FrozenSet, List, NoReturn, Optional, TextIO

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.throttle.models.running_agent import RunningAgent


class AgentSlots:
    """The running slots of the API throttle: one ``flock`` held by a small holder process for each running agent.

    Attributes:
        SUBFOLDER (str): The folder of the slot files in the throttle's folder.
        SCRIPT (Path): The command file the holder runs, ``.claude/hooks/throttle.py``.
        SHELLS (FrozenSet[str]): The process names skipped when the session process is looked for above a hook.
        HELD (str): The line a holder prints once it holds a slot.
        FULL (str): The line a holder prints when every slot is held.
        STARTUP_S (float): How long a hook waits for its holder's first line.
        logger (Logger): Logger instance.

    Notes:
        - **A hook's process ends at once, so it cannot hold a lock for its agent.** The SubagentStart hook starts a
          holder, ``throttle.py hold``, in a session of its own: the holder takes a free slot file
          (``running/slot-<n>.lock``) with ``flock``, writes in it its process, its agent and since when, prints
          ``held`` and keeps the slot until the first of: ``SIGTERM`` from the SubagentStop or StopFailure hook of its
          agent (``release``), the end of the Claude Code session that started the agent, or ``max_hold_s``.
        - **A killed holder never keeps its slot**: the kernel releases a ``flock`` when its process ends, ``SIGKILL``
          included. A session that crashes ends its holders within ``poll_s``.
        - The session is the first process above the hook that is not a shell: Claude Code runs a hook's command
          through ``sh -c``.
        - Reading who runs takes no lock: a slot is held while its file names a holder that runs.
    """

    SUBFOLDER: ClassVar[str] = "running"
    SCRIPT: ClassVar[Path] = Path(__file__).resolve().parents[3] / "hooks" / "throttle.py"
    SHELLS: ClassVar[FrozenSet[str]] = frozenset({"sh", "bash", "dash", "zsh", "fish", "ksh"})
    HELD: ClassVar[str] = "held"
    FULL: ClassVar[str] = "full"
    STARTUP_S: ClassVar[float] = 30.0

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the slots.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _alive(self, pid: int) -> bool:
        """Return whether a process runs: it exists and is no zombie.

        Args:
            pid (int): The process.

        Returns:
            bool: True when it runs.
        """
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        try:
            state = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[0]
        except (OSError, IndexError):
            return True
        return state != "Z"

    def _parent(self, pid: int) -> Optional[int]:
        """Return the parent of a process and its name, read from ``/proc``.

        Args:
            pid (int): The process.

        Returns:
            Optional[int]: The parent, or None when it cannot be read.
        """
        try:
            return int(Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[1])
        except (OSError, IndexError, ValueError):
            self.logger.debug("The parent of process %d cannot be read.", pid)
            return None

    def _name(self, pid: int) -> str:
        """Return the name of a process, empty when it cannot be read.

        Args:
            pid (int): The process.

        Returns:
            str: The name.
        """
        try:
            return Path(f"/proc/{pid}/comm").read_text(encoding="utf-8").strip()
        except OSError:
            return ""

    def _record(self, path: Path) -> JsonTypes.Object:
        """Return what a slot file says of its holder, empty when it names none.

        Args:
            path (Path): The slot file.

        Returns:
            JsonTypes.Object: ``pid``, ``agent`` and ``since``, or nothing.
        """
        try:
            text = path.read_text(encoding="utf-8").strip()
        except OSError:
            return {}
        if not text:
            return {}
        try:
            loaded = json.loads(text)
        except ValueError:
            self.logger.debug("The slot file %s is being written.", path.name)
            return {}
        return loaded if isinstance(loaded, dict) else {}

    def _on_term(self, signum: int, frame: Optional[FrameType]) -> NoReturn:
        """End the holder on ``SIGTERM``, so that its ``finally`` releases the slot.

        Args:
            signum (int): The signal.
            frame (Optional[FrameType]): The frame it interrupted.

        Raises:
            SystemExit: Always, with exit code 0.
        """
        self.logger.debug("The holder got signal %d: it releases its slot.", signum)
        raise SystemExit(0)

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self, throttle: Path) -> Path:
        """Return the folder of the slot files, made if it is missing.

        Args:
            throttle (Path): The throttle's folder.

        Returns:
            Path: The folder.
        """
        folder = throttle / self.SUBFOLDER
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def session_pid(self) -> int:
        """Return the Claude Code session above this process: the first ancestor that is not a shell.

        Returns:
            int: The process, this process's parent when none can be read.
        """
        pid = os.getppid()
        for _ in range(8):
            if self._name(pid) not in self.SHELLS:
                break
            parent = self._parent(pid)
            if parent is None or parent <= 1:
                break
            pid = parent
        self.logger.debug("The session above the hook is process %d (%s).", pid, self._name(pid))
        return pid

    def running(self, throttle: Path) -> List[RunningAgent]:
        """Return the agents that hold a running slot, oldest first.

        Args:
            throttle (Path): The throttle's folder.

        Returns:
            List[RunningAgent]: The agents.
        """
        found: List[RunningAgent] = []
        for path in sorted((throttle / self.SUBFOLDER).glob("slot-*.lock")):
            record = self._record(path)
            pid, since = record.get("pid"), record.get("since")
            if not isinstance(pid, int) or not self._alive(pid):
                continue
            at = float(since) if isinstance(since, (int, float)) else 0.0
            found.append(RunningAgent(pid, str(record.get("agent", "")), at, path.name))
        self.logger.debug("%d agents hold a running slot in %s.", len(found), throttle)
        return sorted(found, key=lambda agent: agent.since)

    def take(self, throttle: Path, count: int, agent: str, session: int) -> bool:
        """Start a holder that takes a free running slot for an agent, and tell whether it took one.

        Args:
            throttle (Path): The throttle's folder.
            count (int): The number of slots.
            agent (str): The agent, as ``<agent type> <agent id>``.
            session (int): The session process whose end releases the slot.

        Returns:
            bool: True when the holder holds a slot, False when every slot is held.

        Raises:
            OSError: When the holder cannot be started or says nothing.
        """
        command = [sys.executable, str(self.SCRIPT), "hold", "--folder", str(throttle), "--slots", str(count)]
        command += ["--agent", agent, "--session-pid", str(session)]
        holder = subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            start_new_session=True,
        )
        line = ""
        if holder.stdout is not None:
            with holder.stdout:
                line = holder.stdout.readline().strip()
        if line == self.HELD:
            self.logger.info("%s took a running slot, held by process %d.", agent, holder.pid)
            return True
        holder.wait(self.STARTUP_S)
        if line == self.FULL:
            self.logger.debug("Every running slot is held: %s waits.", agent)
            return False
        self.logger.error("The holder of %s said %r, not %r.", agent, line, self.HELD)
        raise OSError(f"The holder of {agent} said {line!r}.")

    def claim(self, throttle: Path, count: int, agent: str) -> Optional[TextIO]:
        """Take a free slot for an agent in this process, and write in it who holds it.

        Args:
            throttle (Path): The throttle's folder.
            count (int): The number of slots.
            agent (str): The agent, as ``<agent type> <agent id>``.

        Returns:
            Optional[TextIO]: The open slot file, locked, or None when every slot is held.
        """
        folder = self.folder(throttle)
        for number in range(1, max(count, 1) + 1):
            handle = (folder / f"slot-{number}.lock").open("a+", encoding="utf-8")
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                handle.close()
                continue
            handle.seek(0)
            handle.truncate()
            handle.write(json.dumps({"pid": os.getpid(), "agent": agent, "since": time.time()}) + "\n")
            handle.flush()
            self.logger.debug("%s holds the running slot %s.", agent, handle.name)
            return handle
        self.logger.debug("Every one of the %d running slots is held.", count)
        return None

    def keep(self, handle: TextIO, agent: str, session: int, max_hold_s: float, poll_s: float) -> None:
        """Keep a slot until ``SIGTERM``, the end of the session or ``max_hold_s``, then empty and release it.

        Args:
            handle (TextIO): The open slot file this process locked.
            agent (str): The agent, as ``<agent type> <agent id>``.
            session (int): The session process whose end releases the slot.
            max_hold_s (float): How long the slot is held at most.
            poll_s (float): How often the session is looked at.
        """
        signal.signal(signal.SIGTERM, self._on_term)
        signal.signal(signal.SIGHUP, self._on_term)
        started = time.monotonic()
        try:
            while self._alive(session) and time.monotonic() - started < max_hold_s:
                time.sleep(poll_s)
            if self._alive(session):
                self.logger.warning("%s held its running slot %.0f s: it is released.", agent, max_hold_s)
            else:
                self.logger.info("The session %d of %s ended: its running slot is released.", session, agent)
        finally:
            handle.seek(0)
            handle.truncate()
            handle.flush()
            fcntl.flock(handle, fcntl.LOCK_UN)
            handle.close()

    def release(self, throttle: Path, agent_id: str) -> int:
        """Release the running slots of an agent: ``SIGTERM`` to each holder that names it.

        Args:
            throttle (Path): The throttle's folder.
            agent_id (str): The agent's id, as Claude Code gives it to the hooks.

        Returns:
            int: The number of holders ended.
        """
        ended = 0
        for running in self.running(throttle):
            if running.agent.rsplit(" ", 1)[-1] != agent_id:
                continue
            try:
                os.kill(running.pid, signal.SIGTERM)
            except ProcessLookupError:
                continue
            ended += 1
        self.logger.info("Released %d running slots of the agent %s.", ended, agent_id)
        return ended
