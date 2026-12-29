from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.qa.runner.environment.environment import BuildEnvironmentProcess


class BuildEnvironmentFactory(RunnableFactory[BuildEnvironmentProcess]):
    """Factory that builds the build environment process of one commit.

    Attributes:
        command (List[str]): The ``build-environment`` command, without the commit.
        commit (str): The commit to build.
        folder (Path): The working folder of the command.
        start_timeout_s (Optional[float]): The time limit to print the accepted line, ``None`` for the default.
        logger (Logger): The logger of the factory.
    """

    def __init__(
        self,
        command: Sequence[str],
        commit: str,
        folder: Path,
        start_timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            command (Sequence[str]): The command, without the commit.
            commit (str): The commit to build.
            folder (Path): The working folder of the command.
            start_timeout_s (Optional[float]): The time limit to print the accepted line, ``None`` for the default.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.command: List[str] = list(command)
        self.commit = commit
        self.folder = folder
        self.start_timeout_s = start_timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> BuildEnvironmentProcess:
        """Build a process, not yet initialised.

        Returns:
            BuildEnvironmentProcess: A new process.
        """
        self.logger.debug("Creating the build environment process of commit %s.", self.commit)
        return BuildEnvironmentProcess(self.command, self.commit, self.folder, self.start_timeout_s)
