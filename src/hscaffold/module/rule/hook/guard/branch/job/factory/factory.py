from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.rule.hook.guard.branch.job.job import BranchSyncJob


class BranchSyncJobFactory(RunnableFactory[BranchSyncJob]):
    """Build the job that synchronises the local branches in the background.

    Attributes:
        command (Sequence[str]): The program and its arguments.
        cwd (Path): The folder the command runs in.
        logger (Logger): The logger of the factory.
    """

    def __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None:
        """Create the factory.

        Args:
            command (Sequence[str]): The program and its arguments.
            cwd (Path): The folder the command runs in.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.command = command
        self.cwd = cwd
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> BranchSyncJob:
        """Build a new job, not yet started.

        Returns:
            BranchSyncJob: The new job.
        """
        self.logger.debug("Building a branch synchronisation job.")
        return BranchSyncJob(self.command, self.cwd)
