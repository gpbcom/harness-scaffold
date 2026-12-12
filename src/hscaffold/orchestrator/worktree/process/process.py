from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.orchestrator.worktree.exception import SEWorktreeGitFailedError
from hscaffold.orchestrator.worktree.process.command.command import GitCommand
from hscaffold.orchestrator.worktree.process.command.factory.factory import GitCommandFactory


class GitProcess:
    """Run Git for the orchestrator, as a list of arguments and never through a shell.

    Attributes:
        GIT_TIMEOUT_S (ClassVar[int]): The time one Git call may take, in seconds.
        ACTION (ClassVar[str]): The action every failure suggests.
        executable (str): The Git executable to run.
        logger (Logger): The logger of the process.

    Notes:
        - Every call is one ``GitCommand``, built by its factory and executed, which runs
          ``git -c core.quotepath=false <arguments>`` in the given folder.
        - Git never prompts: ``GIT_TERMINAL_PROMPT`` is ``0`` in its environment.
        - Nothing here commits: the callers choose the sub-commands.
    """

    GIT_TIMEOUT_S: ClassVar[int] = 120
    ACTION: ClassVar[str] = GitCommand.ACTION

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

    def _first_line(self, stderr: bytes) -> str:
        """Return the first non-empty line of Git's error output.

        Args:
            stderr (bytes): The raw error output.

        Returns:
            str: The first non-empty line, or an empty string.
        """
        return next((line.strip() for line in stderr.decode("utf-8", "replace").splitlines() if line.strip()), "")

    async def _execute(self, arguments: List[str], cwd: Path) -> GitCommand:
        """Run Git once and return its finished command.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.

        Returns:
            GitCommand: The finished command, whatever its exit code.

        Raises:
            SEWorktreeGitFailedError: If Git is missing, cannot start or times out.
        """
        command = GitCommandFactory(self.executable, arguments, cwd, self.GIT_TIMEOUT_S).create()
        self.logger.debug("Executing git %s in %s.", command.sub_command, cwd)
        await command.execute()
        return command

    ############################
    # Publicly Exposed Methods #
    ############################

    async def call(self, arguments: List[str], cwd: Path) -> str:
        """Run Git and return its output as text.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.

        Returns:
            str: The standard output, decoded as UTF-8 with ``surrogateescape``.

        Raises:
            SEWorktreeGitFailedError: If Git is missing, times out or exits with an error.
        """
        return (await self.call_bytes(arguments, cwd)).decode("utf-8", errors="surrogateescape")

    async def call_bytes(self, arguments: List[str], cwd: Path) -> bytes:
        """Run Git and return its raw output.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.

        Returns:
            bytes: The raw standard output.

        Raises:
            SEWorktreeGitFailedError: If Git is missing, times out or exits with an error.
        """
        command = await self._execute(arguments, cwd)
        if command.exit_code != 0:
            message = self._first_line(command.stderr) or f"exit code {command.exit_code}"
            self.logger.error("Git %s failed in %s with exit code %s.", command.sub_command, cwd, command.exit_code)
            raise SEWorktreeGitFailedError(
                f"Git {command.sub_command} failed in {cwd}: {message}",
                self.ACTION,
            )
        return command.stdout

    async def probe(self, arguments: List[str], cwd: Path) -> Tuple[int, str]:
        """Run Git and return its exit code and error text, whatever the exit code.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.

        Returns:
            Tuple[int, str]: The exit code and the standard error, decoded as UTF-8.

        Raises:
            SEWorktreeGitFailedError: If Git is missing, cannot start or times out.
        """
        command = await self._execute(arguments, cwd)
        exit_code = command.exit_code if command.exit_code is not None else -1
        self.logger.debug("Git %s exited with %d.", command.sub_command, exit_code)
        return exit_code, command.stderr.decode("utf-8", errors="replace")
