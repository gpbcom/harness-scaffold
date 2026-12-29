from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchUnavailableError
from hscaffold.engine.orchestrator.worktree.scratch.home.home import ScratchHome
from hscaffold.engine.orchestrator.worktree.scratch.scratch import ScratchSpace
from hscaffold.model.engine.orchestrator.worktree.scratch.enums import ScratchKind
from hscaffold.model.engine.orchestrator.worktree.scratch.scratch import ScratchArea
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree


class ThrowawayWorktree(ScratchSpace):
    """The throwaway worktree a read-only agent call works in, beside the main checkout.

    Attributes:
        ACTION (ClassVar[str]): The action an unavailable worktree suggests.
        project (Path): The resolved project folder.
        folder (Optional[Path]): The folder named for the agent, or None for the project itself.
        area (Optional[ScratchArea]): The area ``prepare`` made, or None before it and after ``dispose``.
        checkout (Optional[Path]): The checkout that holds the project, or None before ``prepare`` finds it.
        home (Optional[ScratchHome]): The folder of the throwaway areas, or None outside a prepared call.
        task (Optional[str]): The name of the area, or None outside a prepared call.
        lock (Optional[FileLock]): The held lock of the area, or None outside a prepared call.
        worktree (Optional[Worktree]): The worktree of the call, or None outside a prepared call.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the area.
    """

    ACTION: ClassVar[str] = (
        "Run inside a Git checkout with at least one commit and only readable files, then run again."
    )

    def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the worktree area of one call, without making anything.

        Args:
            project (Path): The project folder.
            folder (Optional[Path]): The folder the agent works in, relative to the project or absolute inside it.
            logger (Optional[Logger]): The logger, this module's by default.
        """
        super().__init__(project, folder)
        self.checkout: Optional[Path] = None
        self.home: Optional[ScratchHome] = None
        self.task: Optional[str] = None
        self.lock: Optional[FileLock] = None
        self.worktree: Optional[Worktree] = None
        self.git: GitProcess = GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _make(self, part: Path) -> ScratchArea:
        """Make the worktree of the call and name the folder the agent works in.

        Args:
            part (Path): The folder of the agent, relative to the project.

        Returns:
            ScratchArea: The worktree area.

        Raises:
            SEScratchUnavailableError: If the area cannot be locked, or the worktree does not hold the folder.
            SEGitError: If the project is not in a Git checkout or Git fails.
            OSError: If the disk refuses an operation.
        """
        top = await self.git.call(["rev-parse", "--show-toplevel"], self.project)
        self.checkout = Path(top.rstrip("\r\n")).resolve()
        self.home = ScratchHome(self.checkout)
        await self.home.sweep()
        self.task = self.home.new_task()
        self.lock = self.home.hold(self.task)
        self.worktree = await self.home.worktrees.create(self.task)
        workdir = self.worktree.path / self.project.relative_to(self.checkout) / part
        if not workdir.is_dir():
            self.logger.error("The worktree %s does not hold the folder %s.", self.worktree.path, workdir)
            raise SEScratchUnavailableError(
                f"The throwaway worktree does not hold the folder {str(workdir)!r}.",
                "Name a folder that Git does not ignore and that is not empty.",
            )
        self.logger.debug("The agent works in the folder %s.", workdir)
        return ScratchArea(
            kind=ScratchKind.WORKTREE,
            root=self.worktree.path,
            workdir=workdir,
            base_tree=self.worktree.base_tree,
        )

    async def _remove(self, home: ScratchHome, task: str) -> None:
        """Remove the worktree of the call, whole or partial, carrying on when the system refuses.

        Args:
            home (ScratchHome): The folder of the throwaway areas.
            task (str): The name of the area.

        Notes:
            - A creation that was interrupted leaves a folder but no ``worktree``, so the folder is removed by name.
            - What stays behind has no lock any more, so the next sweep removes it.
        """
        entry = home.entry_path(task)
        try:
            if self.worktree is not None:
                await home.worktrees.remove(self.worktree)
            elif entry.exists():
                await self.git.probe(["worktree", "remove", "--force", str(entry)], home.root)
                home.tree.discard(entry)
                await self.git.probe(["worktree", "prune"], home.root)
        except (SEGitError, OSError) as error:
            self.logger.warning("Left the worktree %s behind: %s.", entry, type(error).__name__)
            return
        self.logger.debug("No worktree %s is left.", entry)

    async def _changed(self, root: Path, base_tree: str) -> List[str]:
        """List what differs in the worktree from its base tree, ignored files included.

        Args:
            root (Path): The worktree folder.
            base_tree (str): The tree the worktree was made with.

        Returns:
            List[str]: The sorted and unique relative POSIX paths.

        Raises:
            SEGitError: If Git fails.
        """
        await self.git.call(["add", "-A"], root)
        staged = await self.git.call(["diff", "--cached", "--name-only", "-z", "--no-renames", base_tree], root)
        ignored = await self.git.call(["ls-files", "--others", "--ignored", "--exclude-standard", "-z"], root)
        paths = sorted({path for path in f"{staged}{ignored}".split("\0") if path})
        self.logger.debug("The worktree %s has %d changed paths.", root, len(paths))
        return paths

    ############################
    # Publicly Exposed Methods #
    ############################

    async def prepare(self) -> ScratchArea:
        """Make the throwaway worktree, with the uncommitted work of the checkout copied into it.

        Returns:
            ScratchArea: The worktree area.

        Raises:
            SEScratchFolderOutsideError: If the folder is not inside the project.
            SEScratchUnavailableError: If the worktree cannot be made, or does not hold the folder.

        Notes:
            - **On any failure, a cancellation included, neither a worktree nor a lock is left.**
        """
        part = self._folder_part()
        try:
            self.area = await self._make(part)
        except (SEGitError, OSError) as error:
            self.logger.error("Cannot make a throwaway worktree of %s: %s.", self.project, type(error).__name__)
            raise SEScratchUnavailableError(
                f"No throwaway worktree can be made for the project {str(self.project)!r}.",
                self.ACTION,
            ) from error
        finally:
            if self.area is None:
                await self.dispose()
        self.logger.info("Prepared the throwaway worktree %s.", self.area.root)
        return self.area

    async def verify(self) -> None:
        """Refuse any change made to the worktree since ``prepare``, copying nothing back.

        Raises:
            SEAgentWriteRefused: If a file of the worktree was added, changed or removed, ignored files included.
            SEScratchUnavailableError: If the area was not prepared, or Git cannot compare it.
        """
        if self.area is None or self.area.base_tree is None:
            self.logger.error("The project %s is verified before it is prepared.", self.project)
            raise SEScratchUnavailableError(
                "The throwaway area is verified before it is prepared.",
                "Prepare the area before the agent runs.",
            )
        try:
            changed = await self._changed(self.area.root, self.area.base_tree)
        except SEGitError as error:
            self.logger.error("Cannot compare the worktree %s: %s.", self.area.root, type(error).__name__)
            raise SEScratchUnavailableError(
                f"Git cannot compare the throwaway worktree {str(self.area.root)!r}.",
                "Nothing was copied to the project, so run the call again.",
            ) from error
        if changed:
            self._refuse(changed)
        self.logger.info("The throwaway worktree %s is unchanged.", self.area.root)

    async def dispose(self) -> None:
        """Remove the worktree and free its lock.

        Notes:
            It is safe without ``prepare``, after a failed or partial one, and safe to call twice.
        """
        if self.home is not None and self.task is not None and self.lock is not None:
            try:
                await self._remove(self.home, self.task)
            finally:
                self.home.free(self.task, self.lock)
        self.home = None
        self.task = None
        self.lock = None
        self.worktree = None
        self.area = None
        self.logger.debug("Disposed of the throwaway worktree of %s.", self.project)
