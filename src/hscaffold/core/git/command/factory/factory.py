from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.core.git.command.command import GitCommand
from hscaffold.core.runnable.factory.factory import RunnableFactory


class GitCommandFactory(RunnableFactory[GitCommand]):
    """Factory that builds one Git invocation.

    Attributes:
        executable (str): The Git executable to run.
        arguments (List[str]): The arguments given to Git.
        cwd (Path): The folder Git runs in.
        timeout_s (int): The time the invocation may take, in seconds.
        environment (Dict[str, str]): A copy of the extra variables, empty when none were given.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        executable: str,
        arguments: List[str],
        cwd: Path,
        timeout_s: int,
        environment: Optional[Dict[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            executable (str): The Git executable to run.
            arguments (List[str]): The arguments given to Git.
            cwd (Path): The folder Git runs in.
            timeout_s (int): The time the invocation may take, in seconds.
            environment (Optional[Dict[str, str]]): Extra variables for Git, which win over those of the process.
                Copied, so a later change by the caller has no effect.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.executable = executable
        self.arguments = list(arguments)
        self.cwd = cwd
        self.timeout_s = timeout_s
        self.environment = dict(environment) if environment else {}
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
        return GitCommand(self.executable, self.arguments, self.cwd, self.timeout_s, self.environment)
