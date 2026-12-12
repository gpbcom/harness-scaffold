from __future__ import annotations

# Standard library imports
import os
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.orchestrator.worktrees.exceptions import SEWorktreeGitFailedError


class GitProcess:
    """Run Git for the orchestrator, as a list of arguments and never through a shell.

    Attributes:
        GIT_TIMEOUT_S (ClassVar[int]): The time one Git call may take, in seconds.
        ACTION (ClassVar[str]): The action every failure suggests.
        executable (str): The Git executable to run.
        logger (Logger): The logger of the process.

    Notes:
        - Every call runs ``git -c core.quotepath=false <arguments>`` in the given folder.
        - Git never prompts: ``GIT_TERMINAL_PROMPT`` is ``0`` in its environment.
        - Nothing here commits: the callers choose the sub-commands.
    """

    GIT_TIMEOUT_S: ClassVar[int] = 120
    ACTION: ClassVar[str] = "Check that Git is installed and that the folder is a repository, then run it again."

    def __init__(self, executable: str = "git", logger: Optional[Logger] = None) -> None:
        """Create the process runner.

        Args:
            executable (str): The Git executable to run.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.executable = executable
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _environment(self) -> Dict[str, str]:
        """Return the process environment with the Git prompt turned off.

        Returns:
            Dict[str, str]: The environment of this process plus ``GIT_TERMINAL_PROMPT=0``.
        """
        return {**os.environ, "GIT_TERMINAL_PROMPT": "0"}

    def _sub_command(self, arguments: List[str]) -> str:
        """Name the Git sub-command of an argument list.

        Args:
            arguments (List[str]): The arguments given to Git.

        Returns:
            str: The first argument that is no option, or ``git`` when there is none.
        """
        return next((argument for argument in arguments if not argument.startswith("-")), "git")

    def _first_line(self, stderr: bytes) -> str:
        """Return the first non-empty line of Git's error output.

        Args:
            stderr (bytes): The raw error output.

        Returns:
            str: The first non-empty line, or an empty string.
        """
        return next((line.strip() for line in stderr.decode("utf-8", "replace").splitlines() if line.strip()), "")

    def _execute(self, arguments: List[str], cwd: Path) -> subprocess.CompletedProcess[bytes]:
        """Run Git once and return its finished process.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.

        Returns:
            subprocess.CompletedProcess[bytes]: The finished process, whatever its exit code.

        Raises:
            SEWorktreeGitFailedError: If Git is missing, cannot start or times out.
        """
        sub_command = self._sub_command(arguments)
        self.logger.debug("Running %s %s in %s.", self.executable, sub_command, cwd)
        try:
            return subprocess.run(
                [self.executable, "-c", "core.quotepath=false", *arguments],
                cwd=cwd,
                capture_output=True,
                check=False,
                timeout=self.GIT_TIMEOUT_S,
                env=self._environment(),
            )
        except (OSError, subprocess.SubprocessError) as error:
            self.logger.error("Cannot run %s %s (%s).", self.executable, sub_command, type(error).__name__)
            raise SEWorktreeGitFailedError(
                f"Cannot run {self.executable} {sub_command} in {cwd}.",
                self.ACTION,
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def call(self, arguments: List[str], cwd: Path) -> str:
        """Run Git and return its output as text.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.

        Returns:
            str: The standard output, decoded as UTF-8 with ``surrogateescape``.

        Raises:
            SEWorktreeGitFailedError: If Git is missing, times out or exits with an error.
        """
        return self.call_bytes(arguments, cwd).decode("utf-8", errors="surrogateescape")

    def call_bytes(self, arguments: List[str], cwd: Path) -> bytes:
        """Run Git and return its raw output.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.

        Returns:
            bytes: The raw standard output.

        Raises:
            SEWorktreeGitFailedError: If Git is missing, times out or exits with an error.
        """
        result = self._execute(arguments, cwd)
        if result.returncode != 0:
            sub_command = self._sub_command(arguments)
            message = self._first_line(result.stderr) or f"exit code {result.returncode}"
            self.logger.error("Git %s failed in %s with exit code %d.", sub_command, cwd, result.returncode)
            raise SEWorktreeGitFailedError(
                f"Git {sub_command} failed in {cwd}: {message}",
                self.ACTION,
            )
        return result.stdout

    def probe(self, arguments: List[str], cwd: Path) -> Tuple[int, str]:
        """Run Git and return its exit code and error text, whatever the exit code.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.

        Returns:
            Tuple[int, str]: The exit code and the standard error, decoded as UTF-8.

        Raises:
            SEWorktreeGitFailedError: If Git is missing, cannot start or times out.
        """
        result = self._execute(arguments, cwd)
        self.logger.debug("Git %s exited with %d.", self._sub_command(arguments), result.returncode)
        return result.returncode, result.stderr.decode("utf-8", errors="replace")
