from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.load.group_runs import GroupRuns


class CheckCommands:
    """The commands the checks of a ticket run, and the tools they look for on the ``PATH``.

    Attributes:
        TIMEOUT_S (int): How long one command may run.
        NOT_FOUND_CODE (int): The exit code of a command that is not installed.
        TIMED_OUT_CODE (int): The exit code of a command that ran past ``TIMEOUT_S``.
        groups (GroupRuns): Runs each command in its own process group, and kills the whole group.
        logger (Logger): Logger instance.

    Notes:
        - Every command and every look-up of a tool goes through this class, so that a test can stand in for both.
        - **No command leaves a process behind** (TKT-27): each runs in a process group of its own, killed whole when
          it runs past ``TIMEOUT_S``, when it ends with children still running, or when ``checks.py`` is stopped
          (``GroupRuns``). Killing only the command left its pytest-xdist workers, node and docker children running.
        - **The cap leaves room for the full suite on a loaded machine** (TKT-6): at least three times the longest
          run of ``pytest tests`` recorded in a ticket's evidence, and half the verifier's Bash call at most. The
          suite took up to 787 s on a quiet machine, and ran past the old 900 s cap with ten tickets running; it
          then took 937 s (T5.29), past a third of the 2700 s cap, so the cap is now the verifier's half, 3600 s.
    """

    TIMEOUT_S: ClassVar[int] = 3600
    NOT_FOUND_CODE: ClassVar[int] = 127
    TIMED_OUT_CODE: ClassVar[int] = 124

    def __init__(self, groups: Optional[GroupRuns] = None, logger: Optional[Logger] = None) -> None:
        """Create the runner.

        Args:
            groups (Optional[GroupRuns]): Runs the commands in their own process groups. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.groups = groups if groups else GroupRuns()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def run(self, command: List[str], cwd: Path, env: Optional[Dict[str, str]] = None) -> Tuple[int, str]:
        """Run one command and return its exit code with its stdout and stderr, never raising for a missing tool.

        Args:
            command (List[str]): The command and its arguments.
            cwd (Path): The folder it runs in.
            env (Optional[Dict[str, str]]): Variables added to the environment, or None for the environment as it is.

        Returns:
            Tuple[int, str]: The exit code, 127 for a command not found and 124 after ``TIMEOUT_S``, and the output.
        """
        try:
            code, output = self.groups.run_group(command, cwd, env, self.TIMEOUT_S)
        except FileNotFoundError as error:
            self.logger.debug("%s is not installed.", error.filename)
            return self.NOT_FOUND_CODE, f"command not found: {error.filename}"
        if code is None:
            self.logger.debug("%s timed out.", command[0] if command else "")
            return self.TIMED_OUT_CODE, f"timed out after {self.TIMEOUT_S} s"
        return code, output

    def which(self, name: str) -> Optional[str]:
        """Return the path of a tool on the ``PATH``.

        Args:
            name (str): The tool.

        Returns:
            Optional[str]: Its path, or None when it is not installed.
        """
        return shutil.which(name)
