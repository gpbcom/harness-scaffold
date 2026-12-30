from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.git.command.command import GitCommand
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.setup.generation.repository.exception import SERepositoryInitGitFailed


class RepositoryInit(AsyncRunnable):
    """Run ``git init`` in the project folder when it is not a repository yet.

    Attributes:
        GIT_FOLDER (ClassVar[str]): The name of the folder that marks a repository.
        ALREADY_REPOSITORY (ClassVar[str]): The reason given when the folder is already a repository.
        GIT_TIMEOUT_S (ClassVar[int]): The time Git may take, in seconds.
        ACTION (ClassVar[str]): The action every failure suggests.
        project_root (Path): The project folder.
        executable (str): The Git executable to run.
        existing (bool): Whether the folder already held a ``.git`` when ``initialize`` looked.
        reason (Optional[str]): The reason the step was skipped, ``None`` when Git initialised the repository.
        created (bool): Whether ``git init`` created the repository.
        command (Optional[GitCommand]): The ``git init`` invocation, ``None`` until ``run`` builds it.
        logger (Logger): The logger of the step.

    Notes:
        - It never commits, never adds a remote and writes nothing outside ``.git/`` (UC-F1-07, D10).
        - Git runs through ``GitCommand``, which takes a list of arguments, never a shell, never prompts, leaves
          Git's messages untranslated and closes its own process (REQ-T03-09, D63).
        - The results are read from ``reason`` and ``created`` once ``execute`` has returned.
    """

    GIT_FOLDER: ClassVar[str] = ".git"
    ALREADY_REPOSITORY: ClassVar[str] = "already a Git repository"
    GIT_TIMEOUT_S: ClassVar[int] = 60
    ACTION: ClassVar[str] = "Install Git or fix the folder, then run hscaffold init again."

    def __init__(self, project_root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None:
        """Create the step.

        Args:
            project_root (Path): The project folder.
            executable (str): The Git executable to run.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.project_root = project_root
        self.executable = executable
        self.existing = False
        self.reason: Optional[str] = None
        self.created = False
        self.command: Optional[GitCommand] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _git_init(self) -> None:
        """Run ``git init`` in the folder and wait for it.

        Raises:
            SERepositoryInitGitFailed: If Git is missing, times out or exits with an error.
        """
        self.logger.debug("Running %s init in %s.", self.executable, self.project_root)
        self.command = GitCommandFactory(self.executable, ["init"], self.project_root, self.GIT_TIMEOUT_S).create()
        try:
            await self.command.execute()
        except SEGitError as error:
            self.logger.error("Git cannot initialise %s (%s).", self.project_root, type(error).__name__)
            raise SERepositoryInitGitFailed(
                f"Git cannot initialise {self.project_root}: {error.cause}",
                self.ACTION,
            ) from error
        exit_code = self.command.exit_code
        if exit_code != 0:
            lines = [
                line.strip()
                for line in self.command.stderr.decode("utf-8", errors="replace").splitlines()
                if line.strip()
            ]
            message = lines[0] if lines else f"exit code {exit_code}"
            self.logger.error("Git failed in %s with exit code %s.", self.project_root, exit_code)
            raise SERepositoryInitGitFailed(f"Git cannot initialise {self.project_root}: {message}", self.ACTION)
        self.created = True
        self.logger.info("Initialised a Git repository in %s.", self.project_root)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Decide whether the folder is already a repository."""
        self.existing = (self.project_root / self.GIT_FOLDER).exists()
        self.reason = None
        self.created = False
        self.logger.debug("The folder %s holds a .git: %s.", self.project_root, self.existing)

    async def run(self) -> None:
        """Run ``git init`` unless the folder is already a repository.

        Raises:
            SERepositoryInitGitFailed: If Git is missing, times out or exits with an error.
        """
        if self.existing:
            self.reason = self.ALREADY_REPOSITORY
            self.logger.info("The folder %s is already a Git repository.", self.project_root)
            return
        await self._git_init()

    async def close(self) -> None:
        """Stop nothing: ``GitCommand.execute`` closes its own process."""
        self.logger.debug("The step holds no process of its own to stop.")
