from __future__ import annotations

# Standard library imports
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.module.setup.generation.repository.exception import SERepositoryInitGitFailed


class RepositoryInit:
    """Run ``git init`` in the project folder when it is not a repository yet.

    Attributes:
        GIT_FOLDER (ClassVar[str]): The name of the folder that marks a repository.
        ALREADY_REPOSITORY (ClassVar[str]): The reason given when the folder is already a repository.
        GIT_TIMEOUT_S (ClassVar[int]): The time Git may take, in seconds.
        ACTION (ClassVar[str]): The action every failure suggests.
        executable (str): The Git executable to run.
        logger (Logger): The logger of the step.

    Notes:
        - It never commits, never adds a remote and writes nothing outside ``.git/`` (UC-F1-07, D10).
        - Git runs with a list of arguments, never through a shell.
    """

    GIT_FOLDER: ClassVar[str] = ".git"
    ALREADY_REPOSITORY: ClassVar[str] = "already a Git repository"
    GIT_TIMEOUT_S: ClassVar[int] = 60
    ACTION: ClassVar[str] = "Install Git or fix the folder, then run hscaffold init again."

    def __init__(self, executable: str = "git", logger: Optional[Logger] = None) -> None:
        """Create the step.

        Args:
            executable (str): The Git executable to run.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.executable = executable
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_repository(self, project_root: Path) -> bool:
        """Tell whether the folder already holds a ``.git``.

        Args:
            project_root (Path): The project folder.

        Returns:
            bool: ``True`` when ``.git`` exists in the folder.
        """
        return (project_root / self.GIT_FOLDER).exists()

    def initialise(self, project_root: Path) -> Optional[str]:
        """Run ``git init`` unless the folder is already a repository.

        Args:
            project_root (Path): The project folder.

        Returns:
            Optional[str]: The reason the step was skipped, ``None`` when Git initialised the repository.

        Raises:
            SERepositoryInitGitFailed: If Git is missing, times out or exits with an error.
        """
        if self.is_repository(project_root):
            self.logger.info("The folder %s is already a Git repository.", project_root)
            return self.ALREADY_REPOSITORY
        self.logger.debug("Running %s init in %s.", self.executable, project_root)
        try:
            result = subprocess.run(
                [self.executable, "init"],
                cwd=project_root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
                timeout=self.GIT_TIMEOUT_S,
            )
        except (OSError, subprocess.SubprocessError) as error:
            self.logger.error("Cannot run %s (%s).", self.executable, type(error).__name__)
            raise SERepositoryInitGitFailed(
                f"Cannot run {self.executable} in {project_root}.",
                self.ACTION,
            ) from error
        if result.returncode != 0:
            lines = [line.strip() for line in result.stderr.splitlines() if line.strip()]
            message = lines[0] if lines else f"exit code {result.returncode}"
            self.logger.error("Git failed in %s with exit code %d.", project_root, result.returncode)
            raise SERepositoryInitGitFailed(
                f"Git cannot initialise {project_root}: {message}",
                self.ACTION,
            )
        self.logger.info("Initialised a Git repository in %s.", project_root)
        return None
