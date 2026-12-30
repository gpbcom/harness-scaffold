from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.git.command.command import GitCommand
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError


class GitProcess:
    """Run Git for the orchestrator, as a list of arguments and never through a shell.

    Attributes:
        GIT_TIMEOUT_S (ClassVar[int]): The time one Git call may take, in seconds.
        ACTION (ClassVar[str]): The action every failure suggests.
        ERROR_PREFIXES (ClassVar[Tuple[str, ...]]): The prefixes of the lines where Git says why it failed.
        CREDENTIAL_MARKERS (ClassVar[Tuple[str, ...]]): The texts of a failure line that show Git lacked a credential.
        CREDENTIAL_ACTION (ClassVar[str]): The action a failure for lack of a credential suggests.
        executable (str): The Git executable to run.
        logger (Logger): The logger of the process.

    Notes:
        - Every call is one ``GitCommand``, built by its factory and executed, which runs
          ``git -c core.quotepath=false <arguments>`` in the given folder.
        - Git never prompts: ``GIT_TERMINAL_PROMPT`` is ``0`` in its environment.
        - A call that would have asked for a credential, or whose credential is refused, fails at once with Git's
          message, and its action names the credential to set. The failure line is never logged, since it may quote
          a URL.
        - Nothing here commits: the callers choose the sub-commands.
    """

    GIT_TIMEOUT_S: ClassVar[int] = 120
    ACTION: ClassVar[str] = GitCommand.ACTION
    ERROR_PREFIXES: ClassVar[Tuple[str, ...]] = ("fatal:", "error:")
    CREDENTIAL_MARKERS: ClassVar[Tuple[str, ...]] = (
        "terminal prompts disabled",
        "could not read Username",
        "could not read Password",
        "Authentication failed",
    )
    CREDENTIAL_ACTION: ClassVar[str] = (
        "Set the credential of the Git host with hscaffold credentials set, "
        "or give Git a credential helper, then run it again."
    )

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
        """Return the line of Git's error output that says why it failed.

        Args:
            stderr (bytes): The raw error output.

        Returns:
            str: The first line starting with ``fatal:`` or ``error:``, else the first non-empty line, or an empty
            string.

        Notes:
            - Git prints its progress before its failure: ``worktree add`` writes ``Preparing worktree`` first, then
              ``fatal: '<path>' already exists``, and only the second line says what went wrong.
        """
        lines = [line.strip() for line in stderr.decode("utf-8", "replace").splitlines() if line.strip()]
        failure = next((line for line in lines if line.startswith(self.ERROR_PREFIXES)), None)
        self.logger.debug(
            "Git wrote %d lines of error output, a failure line among them: %s.", len(lines), bool(failure)
        )
        return failure if failure is not None else (lines[0] if lines else "")

    def _action(self, line: str) -> str:
        """Return the action to suggest for one failure of Git.

        Args:
            line (str): The line of Git's error output that says why it failed.

        Returns:
            str: ``CREDENTIAL_ACTION`` when the line holds any of ``CREDENTIAL_MARKERS``, else ``ACTION``.
        """
        lacks_credential = any(marker in line for marker in self.CREDENTIAL_MARKERS)
        self.logger.debug("The failure of Git is about a credential: %s.", lacks_credential)
        return self.CREDENTIAL_ACTION if lacks_credential else self.ACTION

    async def _execute(
        self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None
    ) -> GitCommand:
        """Run Git once and return its finished command.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            environment (Optional[Dict[str, str]]): Extra variables for Git, which win over those of the process.

        Returns:
            GitCommand: The finished command, whatever its exit code.

        Raises:
            SEGitError: If Git is missing, cannot start or times out.
        """
        command = GitCommandFactory(self.executable, arguments, cwd, self.GIT_TIMEOUT_S, environment).create()
        self.logger.debug("Executing git %s in %s.", command.sub_command, cwd)
        await command.execute()
        return command

    ############################
    # Publicly Exposed Methods #
    ############################

    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str:
        """Run Git and return its output as text.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            environment (Optional[Dict[str, str]]): Extra variables for Git, which win over those of the process.

        Returns:
            str: The standard output, decoded as UTF-8 with ``surrogateescape``.

        Raises:
            SEGitError: If Git is missing, times out or exits with an error.
        """
        return (await self.call_bytes(arguments, cwd, environment)).decode("utf-8", errors="surrogateescape")

    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes:
        """Run Git and return its raw output.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            environment (Optional[Dict[str, str]]): Extra variables for Git, which win over those of the process.

        Returns:
            bytes: The raw standard output.

        Raises:
            SEGitError: If Git is missing, times out or exits with an error.
        """
        command = await self._execute(arguments, cwd, environment)
        if command.exit_code != 0:
            message = self._first_line(command.stderr) or f"exit code {command.exit_code}"
            self.logger.error("Git %s failed in %s with exit code %s.", command.sub_command, cwd, command.exit_code)
            raise SEGitError(
                f"Git {command.sub_command} failed in {cwd}: {message}",
                self._action(message),
            )
        return command.stdout

    async def probe(
        self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None
    ) -> Tuple[int, str]:
        """Run Git and return its exit code and error text, whatever the exit code.

        Args:
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            environment (Optional[Dict[str, str]]): Extra variables for Git, which win over those of the process.

        Returns:
            Tuple[int, str]: The exit code and the standard error, decoded as UTF-8.

        Raises:
            SEGitError: If Git is missing, cannot start or times out.
        """
        command = await self._execute(arguments, cwd, environment)
        exit_code = command.exit_code if command.exit_code is not None else -1
        self.logger.debug("Git %s exited with %d.", command.sub_command, exit_code)
        return exit_code, command.stderr.decode("utf-8", errors="replace")
