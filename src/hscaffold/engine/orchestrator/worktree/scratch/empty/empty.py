from __future__ import annotations

# Standard library imports
import asyncio
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchUnavailableError
from hscaffold.engine.orchestrator.worktree.scratch.home.home import ScratchHome
from hscaffold.engine.orchestrator.worktree.scratch.scratch import ScratchSpace
from hscaffold.model.engine.orchestrator.worktree.scratch.enums import ScratchKind
from hscaffold.model.engine.orchestrator.worktree.scratch.scratch import ScratchArea


class EmptyFolder(ScratchSpace):
    """The empty throwaway folder an agent of a kind with no tools works in.

    Attributes:
        project (Path): The resolved project folder.
        folder (Optional[Path]): The folder named for the agent, which is ignored.
        area (Optional[ScratchArea]): The area ``prepare`` made, or None before it and after ``dispose``.
        home (Optional[ScratchHome]): The folder that holds the throwaway areas, or None before ``prepare``.
        task (Optional[str]): The name of the area, or None while no area is held.
        lock (Optional[FileLock]): The held lock of the area, or None while no area is held.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the area.
    """

    def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the area of one call of a kind with no tools, without making anything.

        Args:
            project (Path): The project folder.
            folder (Optional[Path]): The folder named for the agent, ignored since it reads nothing of the project.
            logger (Optional[Logger]): The logger, this module's by default.
        """
        super().__init__(project, folder)
        self.home: Optional[ScratchHome] = None
        self.task: Optional[str] = None
        self.lock: Optional[FileLock] = None
        self.git: GitProcess = GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fail_listing(self, error: OSError) -> None:
        """Refuse to judge a folder that cannot be read in full.

        Args:
            error (OSError): The failure of the listing.

        Raises:
            SEScratchUnavailableError: Always.
        """
        self.logger.error("Cannot read the folder %s: %s.", error.filename, type(error).__name__)
        raise SEScratchUnavailableError(
            f"The throwaway folder {str(error.filename)!r} cannot be read.",
            "Check the tools of the agent, then run again.",
        ) from error

    def _written(self, folder: Path) -> List[str]:
        """List everything below the throwaway folder, symbolic links not followed.

        Args:
            folder (Path): The throwaway folder.

        Returns:
            List[str]: The sorted relative POSIX paths of the files and folders.

        Raises:
            SEScratchUnavailableError: If the folder, or one below it, is gone or cannot be read.
        """
        paths = sorted(
            Path(parent, name).relative_to(folder).as_posix()
            for parent, folders, files in os.walk(folder, onerror=self._fail_listing)
            for name in folders + files
        )
        self.logger.debug("Found %d entries in the folder %s.", len(paths), folder)
        return paths

    async def _root(self) -> Path:
        """Return the folder beside which the throwaway folder is placed.

        Returns:
            Path: The top folder of the Git checkout of the project, or the project folder outside Git.
        """
        arguments = ["rev-parse", "--show-toplevel"]
        try:
            exit_code, _ = await self.git.probe(arguments, self.project)
            if exit_code == 0:
                top = await self.git.call(arguments, self.project)
                self.logger.debug("The project %s is in a Git checkout.", self.project)
                return Path(top.rstrip("\r\n"))
        except SEGitError as error:
            self.logger.warning("Git cannot tell the checkout of %s: %s.", self.project, type(error).__name__)
            return self.project
        self.logger.debug("The project %s is outside Git.", self.project)
        return self.project

    ############################
    # Publicly Exposed Methods #
    ############################

    async def prepare(self) -> ScratchArea:
        """Remove the leftover areas, then make the empty folder and hold its lock.

        Returns:
            ScratchArea: The empty area, its working folder the folder itself.

        Raises:
            SEScratchUnavailableError: If the folder cannot be made or its lock cannot be taken.
        """
        self.home = ScratchHome(await self._root())
        try:
            await self.home.sweep()
            self.task = self.home.new_task()
            self.lock = self.home.hold(self.task)
            entry = self.home.entry_path(self.task)
            entry.mkdir()
        except OSError as error:
            await self.dispose()
            self.logger.error("Cannot make a throwaway folder in %s: %s.", self.home.path, type(error).__name__)
            raise SEScratchUnavailableError(
                f"The throwaway folder cannot be made in {str(self.home.path)!r}.",
                ScratchHome.ACTION,
            ) from error
        self.area = ScratchArea(kind=ScratchKind.EMPTY, root=entry, workdir=entry, base_tree=None)
        self.logger.info("Prepared the empty folder %s.", entry)
        return self.area

    async def verify(self) -> None:
        """Refuse any file or folder written in the throwaway folder.

        Raises:
            SEAgentWriteRefused: If something is in the folder.
            SEScratchUnavailableError: If the area was not prepared, or the folder cannot be read.
        """
        if self.area is None:
            self.logger.error("The empty folder of %s is verified before it is prepared.", self.project)
            raise SEScratchUnavailableError(
                "The throwaway area is verified before it is prepared.",
                "Prepare the area before the agent runs.",
            )
        written = await asyncio.to_thread(self._written, self.area.root)
        if written:
            self._refuse(written)
        self.logger.info("The folder %s is still empty.", self.area.root)

    async def dispose(self) -> None:
        """Remove the throwaway folder, whatever it holds, and free its lock.

        Notes:
            - It is safe after a failed or partial ``prepare``, without ``prepare``, and safe to call twice.
            - A folder that cannot be removed is left for the sweep of a later call.
        """
        if self.home is None or self.task is None or self.lock is None:
            self.logger.debug("No throwaway folder of %s is held.", self.project)
            return
        entry = self.home.entry_path(self.task)
        removed = FileTree().discard(entry)
        self.home.free(self.task, self.lock)
        self.task = None
        self.lock = None
        self.area = None
        self.logger.info("Freed the empty folder %s, removed: %s.", entry, removed)
