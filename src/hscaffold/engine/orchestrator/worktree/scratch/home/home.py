from __future__ import annotations

# Standard library imports
import os
import secrets
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.file.lock.exception import SELockUnavailableError
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchUnavailableError
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder


class ScratchHome:
    """The folder beside the main checkout that holds the throwaway areas of one-off calls, with their locks.

    Attributes:
        TICKET (ClassVar[str]): The reserved ticket name given to ``WorktreeFolder``.
        LOCK_SUFFIX (ClassVar[str]): The suffix of an area's lock file, after the name of its folder.
        PATCH_SUFFIX (ClassVar[str]): The suffix of the patch file that ``WorktreeFolder`` writes beside an area.
        ACTION (ClassVar[str]): The action an unavailable area suggests.
        root (Path): The resolved main checkout, or the project folder outside Git.
        worktrees (WorktreeFolder): The worktree folder of the reserved ticket name.
        git (GitProcess): The Git runner.
        tree (FileTree): What removes an area's folder, read-only files included.
        logger (Logger): The logger of the folder.

    Notes:
        - **An area is in use as long as the lock of its file is held.**
            The system drops the lock when its holder dies, even killed, so a lock that can be taken, or a missing
            lock file, marks a leftover.
    """

    TICKET: ClassVar[str] = "scratch"
    LOCK_SUFFIX: ClassVar[str] = ".lock"
    PATCH_SUFFIX: ClassVar[str] = ".patch"
    ACTION: ClassVar[str] = "Check that the folder beside the checkout is writable, then run again."

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the folder handle, without touching the disk.

        Args:
            root (Path): The main checkout, or the project folder outside Git.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root.resolve()
        self.worktrees = WorktreeFolder(root, self.TICKET)
        self.git = GitProcess()
        self.tree = FileTree()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_current(self, lock: FileLock) -> bool:
        """Tell whether a held lock is still on the file that its path names.

        Args:
            lock (FileLock): The held lock.

        Returns:
            bool: ``False`` when a sweep deleted the file between its opening and its locking.
        """
        if lock.handle is None:
            self.logger.debug("The lock %s is not held.", lock.path)
            return False
        try:
            return os.path.samestat(os.fstat(lock.handle), os.stat(lock.path))
        except OSError as error:
            self.logger.debug("The lock file %s is gone: %s.", lock.path, type(error).__name__)
            return False

    def _take(self, path: Path) -> Optional[FileLock]:
        """Take the lock of a file that a sweep judges.

        Args:
            path (Path): The lock file.

        Returns:
            Optional[FileLock]: The held lock, or ``None`` when another holder keeps it or it cannot be opened.
        """
        lock = FileLock(path)
        try:
            taken = lock.try_acquire()
        except SELockUnavailableError as error:
            self.logger.warning("Left the area of %s, its lock cannot be opened: %s.", path, type(error).__name__)
            return None
        self.logger.debug("The lock %s was free: %s.", path, taken)
        return lock if taken else None

    def _delete_file(self, path: Path, lock: Optional[FileLock] = None) -> None:
        """Delete a file beside the areas, its lock released first, carrying on when the system refuses.

        Args:
            path (Path): The lock file or the patch file.
            lock (Optional[FileLock]): The lock to release first, or ``None`` when none is held.

        Notes:
            - The lock is released first, because Windows refuses to delete an open file.
        """
        try:
            if lock is not None:
                lock.release()
            path.unlink(missing_ok=True)
        except OSError as error:
            self.logger.warning("Left the file %s behind: %s.", path, type(error).__name__)
            return
        self.logger.debug("Deleted the file %s, if it was there.", path)

    def _entries(self) -> List[Path]:
        """List the folders of the throwaway areas.

        Returns:
            List[Path]: The sorted folders whose name starts with ``scratch-``, symbolic links left out.
        """
        if not self.path.is_dir():
            self.logger.debug("There is no folder %s.", self.path)
            return []
        prefix = f"{self.TICKET}-"
        found = sorted(
            child
            for child in self.path.iterdir()
            if child.name.startswith(prefix) and child.is_dir() and not child.is_symlink()
        )
        self.logger.debug("Found %d areas in %s.", len(found), self.path)
        return found

    def _orphan_locks(self) -> List[Path]:
        """List the lock files of the areas whose folder is missing.

        Returns:
            List[Path]: The sorted lock files.
        """
        if not self.path.is_dir():
            self.logger.debug("There is no folder %s.", self.path)
            return []
        found = sorted(
            lock_file
            for lock_file in self.path.glob(f"{self.TICKET}-*{self.LOCK_SUFFIX}")
            if lock_file.is_file() and not lock_file.with_name(lock_file.name[: -len(self.LOCK_SUFFIX)]).is_dir()
        )
        self.logger.debug("Found %d lock files without an area.", len(found))
        return found

    async def _probe(self, arguments: List[str]) -> None:
        """Run one Git call of a sweep, whose failure is only reported.

        Args:
            arguments (List[str]): The arguments given to Git, run in the root.
        """
        try:
            exit_code, _ = await self.git.probe(arguments, self.root)
        except SEGitError as error:
            self.logger.warning("Git %s %s could not run: %s.", arguments[0], arguments[1], type(error).__name__)
            return
        if exit_code != 0:
            self.logger.warning("Git %s %s failed with exit code %d.", arguments[0], arguments[1], exit_code)
            return
        self.logger.debug("Ran git %s %s.", arguments[0], arguments[1])

    async def _clear(self, entry: Path) -> bool:
        """Remove the folder of one leftover area, registered by Git or not.

        Args:
            entry (Path): The folder of the area.

        Returns:
            bool: ``True`` when the folder is gone.
        """
        await self._probe(["worktree", "remove", "--force", str(entry)])
        gone = self.tree.discard(entry)
        if gone:
            self._delete_file(entry.with_name(f"{entry.name}{self.PATCH_SUFFIX}"))
            self.logger.info("Removed the leftover area %s.", entry)
        return gone

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Return the folder that holds the throwaway areas, beside the checkout.

        Returns:
            Path: The folder of the worktrees of the waves.
        """
        return self.worktrees.path

    def new_task(self) -> str:
        """Return a new name for one area.

        Returns:
            str: The process identifier and eight random hexadecimal digits.
        """
        return f"{os.getpid()}-{secrets.token_hex(4)}"

    def entry_path(self, task: str) -> Path:
        """Return the folder of one area.

        Args:
            task (str): The name of the area.

        Returns:
            Path: The folder ``scratch-<task>``.
        """
        return self.worktrees.worktree_path(task)

    def lock_path(self, task: str) -> Path:
        """Return the lock file of one area.

        Args:
            task (str): The name of the area.

        Returns:
            Path: The file ``scratch-<task>.lock``.
        """
        return self.path / f"{self.TICKET}-{task}{self.LOCK_SUFFIX}"

    def hold(self, task: str) -> FileLock:
        """Take the lock of one area, before its folder is made.

        Args:
            task (str): The name of the area.

        Returns:
            FileLock: The held lock.

        Raises:
            SEScratchUnavailableError: If the lock file cannot be made, or its lock cannot be taken.
        """
        lock = FileLock(self.lock_path(task))
        try:
            taken = lock.try_acquire()
        except SELockUnavailableError as error:
            self.logger.error("Cannot make the lock file %s: %s.", lock.path, type(error).__name__)
            raise SEScratchUnavailableError(f"Cannot make the lock file {lock.path}.", self.ACTION) from error
        if not taken or not self._is_current(lock):
            lock.release()
            self.logger.error("Cannot take the lock %s.", lock.path)
            raise SEScratchUnavailableError(f"Cannot take the lock {lock.path}.", self.ACTION)
        self.logger.debug("Holding the area %s.", task)
        return lock

    def free(self, task: str, lock: FileLock) -> None:
        """Release the lock of one area and delete its file, safely more than once.

        Args:
            task (str): The name of the area.
            lock (FileLock): The lock that ``hold`` returned.

        Notes:
            - The folder of the areas is removed when it is empty.
        """
        self._delete_file(self.lock_path(task), lock)
        try:
            self.path.rmdir()
        except OSError as error:
            self.logger.debug("Kept the folder %s: %s.", self.path, type(error).__name__)

    async def sweep(self) -> int:
        """Remove every leftover area, those whose call has ended without removing them.

        Returns:
            int: The number of areas removed.

        Notes:
            - An area whose lock another holder keeps is never touched.
        """
        removed = 0
        for entry in self._entries():
            lock_file = self.lock_path(entry.name[len(self.TICKET) + 1 :])
            lock: Optional[FileLock] = None
            if lock_file.exists():
                lock = self._take(lock_file)
                if lock is None:
                    self.logger.debug("The area %s is in use.", entry)
                    continue
            if entry.is_dir() and await self._clear(entry):
                removed += 1
                self._delete_file(lock_file, lock)
            elif lock is not None:
                lock.release()
        for lock_file in self._orphan_locks():
            lock = self._take(lock_file)
            if lock is not None:
                self._delete_file(lock_file, lock)
        await self._probe(["worktree", "prune"])
        self.logger.info("Removed %d leftover areas of %s.", removed, self.path)
        return removed
