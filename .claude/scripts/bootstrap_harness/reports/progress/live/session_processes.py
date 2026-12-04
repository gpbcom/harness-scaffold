from __future__ import annotations

# Standard library imports
import json
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Set

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class SessionProcesses:
    """The Claude Code sessions whose process still runs, read from ``<claude config>/sessions/<pid>.json``.

    Attributes:
        SESSIONS_FOLDER (str): The folder of the configuration where each running session registers.
        PROC (Path): Linux's folder of the running processes.
        START_FIELD (int): The place of the process start time among the fields of ``/proc/<pid>/stat`` that follow
            the command name.
        logger (Logger): Logger instance.

    Notes:
        - A workflow run is ``<claude config>/projects/<project>/<session>/subagents/workflows/<run>/``: it lives no
          longer than the process of its session. **A session restart kills its runs and writes no end event**, so
          their journals alone kept them live: the report showed the agents working, and a re-run of the same ticket
          took the dead run for another session's and stopped itself (L-66).
        - On Linux the start time the session recorded (``procStart``) must match the process's own, so that a pid
          the system gave again to another process does not keep a dead session alive.
        - **Unknown is never dead**: without a ``sessions`` folder (an older Claude Code), or on a system that cannot
          probe a process, every answer is ``None`` and the callers keep their journal rules.
    """

    SESSIONS_FOLDER: ClassVar[str] = "sessions"
    PROC: ClassVar[Path] = Path("/proc")
    START_FIELD: ClassVar[int] = 19

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reading of the sessions.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _process_alive(self, pid: int, started: str) -> bool:
        """Return whether a session's process still runs.

        Args:
            pid (int): The process the session registered.
            started (str): The start time it recorded (``procStart``), empty when it recorded none.

        Returns:
            bool: ``True`` when the process runs, or when this system cannot tell.
        """
        if (self.PROC / "self" / "stat").is_file():
            try:
                text = (self.PROC / str(pid) / "stat").read_text(encoding="utf-8")
            except OSError:
                self.logger.debug("Process %d has exited.", pid)
                return False
            fields = text[text.rindex(")") + 2 :].split()
            same = not started or (len(fields) > self.START_FIELD and fields[self.START_FIELD] == started)
            self.logger.debug("Process %d runs, %s.", pid, "its own" if same else "but it is another process now")
            return same
        if os.name != "posix":
            self.logger.debug("This system cannot probe process %d: counted as running.", pid)
            return True
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            self.logger.debug("Process %d has exited.", pid)
            return False
        except PermissionError:
            self.logger.debug("Process %d runs under another user.", pid)
        return True

    ############################
    # Publicly Exposed Methods #
    ############################

    def live_sessions(self, config: Path) -> Optional[Set[str]]:
        """Return the sessions of a Claude Code configuration whose process still runs.

        Args:
            config (Path): Claude Code's configuration folder.

        Returns:
            Optional[Set[str]]: The session IDs, or ``None`` when the configuration has no ``sessions`` folder.
        """
        folder = config / self.SESSIONS_FOLDER
        if not folder.is_dir():
            self.logger.debug("No sessions folder in %s: the sessions are unknown.", config)
            return None
        found: Set[str] = set()
        for path in sorted(folder.glob("*.json")):
            try:
                entry: JsonTypes.Value = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as error:
                self.logger.warning("Skipped the session file %s: %s.", path.name, type(error).__name__)
                continue
            if not isinstance(entry, dict):
                self.logger.warning("Skipped the session file %s: it is no object.", path.name)
                continue
            pid, session = entry.get("pid"), entry.get("sessionId")
            if isinstance(pid, bool) or not isinstance(pid, int) or not isinstance(session, str):
                self.logger.warning("Skipped the session file %s: no pid or no session ID.", path.name)
                continue
            if self._process_alive(pid, str(entry.get("procStart") or "")):
                found.add(session)
        self.logger.debug("%d sessions run in %s.", len(found), config)
        return found

    def run_alive(self, run: Path) -> Optional[bool]:
        """Return whether the session that started a workflow run still runs.

        Args:
            run (Path): The folder of the run,
                ``<claude config>/projects/<project>/<session>/subagents/workflows/<run>``.

        Returns:
            Optional[bool]: ``False`` when its session's process exited, ``True`` when it runs, and ``None`` when
                that cannot be known (no ``sessions`` folder, or a folder not shaped like a run).
        """
        parents = run.parents
        if len(parents) < 6 or (parents[0].name, parents[1].name, parents[4].name) != (
            "workflows",
            "subagents",
            "projects",
        ):
            self.logger.debug("Run %s is not in a session folder: its session is unknown.", run.name)
            return None
        sessions = self.live_sessions(parents[5])
        if sessions is None:
            return None
        alive = parents[2].name in sessions
        self.logger.debug("Run %s: its session %s %s.", run.name, parents[2].name, "runs" if alive else "has exited")
        return alive
