from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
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
        process (Optional[asyncio.subprocess.Process]): The Git process, ``None`` until ``run`` starts it.
        logger (Logger): The logger of the step.

    Notes:
        - It never commits, never adds a remote and writes nothing outside ``.git/`` (UC-F1-07, D10).
        - Git runs with a list of arguments, never through a shell.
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
        self.process: Optional[asyncio.subprocess.Process] = None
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
        try:
            self.process = await asyncio.create_subprocess_exec(
                self.executable,
                "init",
                cwd=self.project_root,
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except OSError as error:
            self.logger.error("Cannot run %s (%s).", self.executable, type(error).__name__)
            raise SERepositoryInitGitFailed(
                f"Cannot run {self.executable} in {self.project_root}.",
                self.ACTION,
            ) from error
        try:
            _, errors = await asyncio.wait_for(self.process.communicate(), self.GIT_TIMEOUT_S)
        except TimeoutError as error:
            self.logger.error("Git took more than %d seconds in %s.", self.GIT_TIMEOUT_S, self.project_root)
            raise SERepositoryInitGitFailed(
                f"Git cannot initialise {self.project_root}: it took more than {self.GIT_TIMEOUT_S} seconds.",
                self.ACTION,
            ) from error
        exit_code = self.process.returncode
        if exit_code != 0:
            lines = [line.strip() for line in errors.decode("utf-8", errors="replace").splitlines() if line.strip()]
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
        """Kill Git if it still runs, and wait for it."""
        process = self.process
        if process is None or process.returncode is not None:
            self.logger.debug("No Git process is left to stop.")
            return
        self.logger.warning("Killing %s in %s.", self.executable, self.project_root)
        try:
            process.kill()
        except ProcessLookupError:
            self.logger.debug("Git ended before it was killed.")
        await process.wait()
