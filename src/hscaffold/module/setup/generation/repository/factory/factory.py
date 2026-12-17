from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.setup.generation.repository.init import RepositoryInit


class RepositoryInitFactory(RunnableFactory[RepositoryInit]):
    """Factory that builds the ``git init`` of one project folder.

    Attributes:
        project_root (Path): The project folder.
        executable (str): The Git executable to run.
        logger (Logger): Logger instance.
    """

    def __init__(self, project_root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None:
        """Create the factory.

        Args:
            project_root (Path): The project folder.
            executable (str): The Git executable to run.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.project_root = project_root
        self.executable = executable
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> RepositoryInit:
        """Build a new ``git init``.

        Returns:
            RepositoryInit: A new runnable, not yet initialised.
        """
        self.logger.debug("Creating the git init of %s.", self.project_root)
        return RepositoryInit(self.project_root, self.executable)
