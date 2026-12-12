from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.orchestrator.worktree.process.command.command import GitCommand
from hscaffold.runnable.factory.factory import RunnableFactory


class GitCommandFactory(RunnableFactory[GitCommand]):
    """Factory that builds one Git invocation.

    Attributes:
        executable (str): The Git executable to run.
        arguments (List[str]): The arguments given to Git.
        cwd (Path): The folder Git runs in.
        timeout_s (int): The time the invocation may take, in seconds.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        executable: str,
        arguments: List[str],
        cwd: Path,
        timeout_s: int,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            executable (str): The Git executable to run.
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            timeout_s (int): The time the invocation may take, in seconds.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.executable = executable
        self.arguments = list(arguments)
        self.cwd = cwd
        self.timeout_s = timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> GitCommand:
        """Build a new Git invocation.

        Returns:
            GitCommand: A new command, not yet initialised.
        """
        self.logger.debug("Creating a Git command for %s in %s.", self.arguments[:1], self.cwd)
        return GitCommand(self.executable, self.arguments, self.cwd, self.timeout_s)
