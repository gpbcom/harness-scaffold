from __future__ import annotations

# Standard library imports
import shutil
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.load.group_runs import GroupRuns


class CheckCommands:
    """The commands the checks of a ticket run, and the tools they look for on the ``PATH``.

    Attributes:
        TIMEOUT_S (int): How long one command may run, at most.
        DEADLINE_S (int): How long all the commands of one run may take together, counted from the runner's creation.
        CLEANUP_TIMEOUT_S (int): How long one cleanup command may run, even past the deadline.
        NOT_FOUND_CODE (int): The exit code of a command that is not installed.
        TIMED_OUT_CODE (int): The exit code of a command that ran past its cap, or that the deadline left unstarted.
        groups (GroupRuns): Runs each command in its own process group, and kills the whole group.
        deadline_s (float): How long the commands of this run may take together, ``DEADLINE_S`` by default.
        ends_at_s (float): The ``time.monotonic()`` reading at which the run's deadline passes.
        logger (Logger): Logger instance.

    Notes:
        - Every command and every look-up of a tool goes through this class, so that a test can stand in for both.
        - **No command leaves a process behind** (TKT-27): each runs in a process group of its own, killed whole when
          it runs past its cap, when it ends with children still running, or when ``checks.py`` is stopped
          (``GroupRuns``). Killing only the command left its pytest-xdist workers, node and docker children running.
        - **The cap leaves room for the full suite on a loaded machine** (TKT-6): ``TIMEOUT_S`` is at least three
          times the longest run of ``pytest tests`` recorded in a ticket's evidence. The suite took up to 787 s on a
          quiet machine and ran past the old 900 s cap with ten tickets running, then 937 s (T5.29), then 1256 s
          (T9.67), past a third of the 3600 s cap, so the cap rose to 4800 s (L-201), then 1611 s (T9.39, with six
          tickets running), past a third of it, so the cap rose to 5400 s (L-207), then 1823 s (T9.40, with four
          tickets running), past a third of it, so the cap rose to 6000 s (L-208), then 2111 s (T9.76, with four
          tickets running), past a third of it, so the cap is now 6600 s, equal to ``DEADLINE_S`` (L-226): the
          next growth past 2200 s needs the suite split, not a larger cap.
        - **A run of ``checks.py`` ends inside the verifier's one Bash call of 7200 s** (TKT-6, L-201): every command
          is capped at ``TIMEOUT_S`` or at the time left before ``DEADLINE_S``, whichever is shorter, and a command
          the deadline leaves no time for is not started and reports ``TIMED_OUT_CODE``. The cap alone could not do
          both: two commands of 3600 s already filled the Bash call, and the suite outgrew a third of it. The
          deadline counts from the runner's creation, so the wait for a heavy-work slot uses it too: ``checks.py``
          makes one runner per run.
        - **The cleanup still runs past the deadline** (TKT-27): ``tidy`` caps each cleanup command at
          ``CLEANUP_TIMEOUT_S`` only, so the clean tree is always removed. ``DEADLINE_S`` leaves the Bash call room
          for the kill of the command the deadline cut, two cleanup commands and the removal of the tree.
    """

    TIMEOUT_S: ClassVar[int] = 6600
    DEADLINE_S: ClassVar[int] = 6600
    CLEANUP_TIMEOUT_S: ClassVar[int] = 120
    NOT_FOUND_CODE: ClassVar[int] = 127
    TIMED_OUT_CODE: ClassVar[int] = 124

    def __init__(
        self, groups: Optional[GroupRuns] = None, deadline_s: Optional[float] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the runner, its run's deadline starting now.

        Args:
            groups (Optional[GroupRuns]): Runs the commands in their own process groups. Defaults to a new one.
            deadline_s (Optional[float]): How long the commands of the run may take together. Defaults to
                ``DEADLINE_S``.
            logger (Optional[Logger]): Logger instance.
        """
        self.groups = groups if groups else GroupRuns()
        self.deadline_s = deadline_s if deadline_s is not None else self.DEADLINE_S
        self.ends_at_s = time.monotonic() + self.deadline_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _run_capped(
        self, command: List[str], cwd: Path, env: Optional[Dict[str, str]], cap_s: float, reason: str
    ) -> Tuple[int, str]:
        """Run one command for at most ``cap_s`` seconds, never raising for a missing tool.

        Args:
            command (List[str]): The command and its arguments.
            cwd (Path): The folder it runs in.
            env (Optional[Dict[str, str]]): Variables added to the environment, or None for the environment as it is.
            cap_s (float): How long it may run.
            reason (str): What set the cap, added to the output of a command that ran past it.

        Returns:
            Tuple[int, str]: The exit code, 127 for a command not found and 124 past ``cap_s``, and the output.
        """
        try:
            code, output = self.groups.run_group(command, cwd, env, cap_s)
        except FileNotFoundError as error:
            self.logger.debug("%s is not installed.", error.filename)
            return self.NOT_FOUND_CODE, f"command not found: {error.filename}"
        if code is None:
            self.logger.warning("%s timed out after %.0f s%s.", command[0] if command else "", cap_s, reason)
            return self.TIMED_OUT_CODE, f"timed out after {cap_s:.0f} s{reason}"
        return code, output

    ############################
    # Publicly Exposed Methods #
    ############################

    def left_s(self) -> float:
        """Return how many seconds are left before the run's deadline.

        Returns:
            float: The seconds left, 0 once the deadline has passed.
        """
        return max(0.0, self.ends_at_s - time.monotonic())

    def run(self, command: List[str], cwd: Path, env: Optional[Dict[str, str]] = None) -> Tuple[int, str]:
        """Run one command and return its exit code with its stdout and stderr, never raising for a missing tool.

        Args:
            command (List[str]): The command and its arguments.
            cwd (Path): The folder it runs in.
            env (Optional[Dict[str, str]]): Variables added to the environment, or None for the environment as it is.

        Returns:
            Tuple[int, str]: The exit code, 127 for a command not found and 124 after ``TIMEOUT_S``, after the time
            left before the run's deadline, or when the deadline has passed, and the output.

        Notes:
            The command is capped at ``TIMEOUT_S`` or at the time left before the deadline, whichever is shorter, so
            that the run never outlives its deadline (L-201).
        """
        left = self.left_s()
        if left <= 0:
            self.logger.warning(
                "%s was not started: the run's deadline of %.0f s has passed.",
                command[0] if command else "",
                self.deadline_s,
            )
            return self.TIMED_OUT_CODE, f"not started: the run's deadline of {self.deadline_s:.0f} s had passed"
        if left < self.TIMEOUT_S:
            self.logger.debug("%s is capped at the %.0f s left before the run's deadline.", command[0], left)
            return self._run_capped(
                command, cwd, env, left, f", the time left before the run's deadline of {self.deadline_s:.0f} s"
            )
        return self._run_capped(command, cwd, env, self.TIMEOUT_S, "")

    def tidy(self, command: List[str], cwd: Path) -> Tuple[int, str]:
        """Run one cleanup command, capped at ``CLEANUP_TIMEOUT_S`` whatever the time left before the deadline.

        Args:
            command (List[str]): The command and its arguments.
            cwd (Path): The folder it runs in.

        Returns:
            Tuple[int, str]: The exit code, 127 for a command not found and 124 after ``CLEANUP_TIMEOUT_S``, and the
            output.

        Notes:
            A run cut by its deadline still removes what it made (TKT-27): its cleanup is never refused for want of
            time.
        """
        self.logger.debug("Cleaning up with %s.", command[0] if command else "")
        return self._run_capped(command, cwd, None, self.CLEANUP_TIMEOUT_S, "")

    def which(self, name: str) -> Optional[str]:
        """Return the path of a tool on the ``PATH``.

        Args:
            name (str): The tool.

        Returns:
            Optional[str]: Its path, or None when it is not installed.
        """
        return shutil.which(name)
