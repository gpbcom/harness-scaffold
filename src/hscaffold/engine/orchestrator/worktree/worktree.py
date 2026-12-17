from __future__ import annotations

# Standard library imports
import os
import shutil
import stat
import sys
from logging import Logger, getLogger
from pathlib import Path
from types import TracebackType
from typing import Callable, ClassVar, List, Optional, Tuple, Type

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.exception import SEWorktreeGitFailedError
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree


class WorktreeFolder:
    """The folder beside the main checkout that holds the worktrees of one ticket's run.

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of the folder's name, after the checkout's name.
        ACTION (ClassVar[str]): The action a failed worktree suggests.
        checkout (Path): The resolved main checkout.
        ticket (str): The identifier of the ticket.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the folder.

    Notes:
        - The folder is never in the temporary folder of the system.
        - **Nothing here commits, nor moves the HEAD or the index of the main checkout.**
        - A worktree starts detached at ``HEAD``, with the uncommitted work of the checkout copied and staged in its
          own index, so that its base tree is the state the worker started from.
        - Every method that runs Git is a coroutine, because each Git call is one ``GitCommand`` awaited through
          ``GitProcess``.
    """

    SUFFIX: ClassVar[str] = "-hscaffold"
    ACTION: ClassVar[str] = "Check that Git is installed and that the checkout is clean enough to copy, then run again."

    def __init__(self, checkout: Path, ticket: str, logger: Optional[Logger] = None) -> None:
        """Create the folder handle.

        Args:
            checkout (Path): The main checkout.
            ticket (str): The identifier of the ticket.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.checkout = checkout.resolve()
        self.ticket = ticket
        self.git = GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _clear_read_only(self, function: Callable[..., None], path: str, error: BaseException) -> None:
        """Clear the read-only bit of a path ``shutil.rmtree`` could not delete, and try again.

        Args:
            function (Callable[..., None]): The function that failed.
            path (str): The path it failed on.
            error (BaseException): The error it raised.

        Raises:
            OSError: If the retry fails again.
        """
        self.logger.debug("Clearing the read-only bit of %s after %s.", path, type(error).__name__)
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD | stat.S_IEXEC)
        function(path)

    def _clear_read_only_info(
        self,
        function: Callable[..., None],
        path: str,
        info: Tuple[Type[BaseException], BaseException, Optional[TracebackType]],
    ) -> None:
        """Clear the read-only bit of a path, for the ``onerror`` hook of Python 3.11.

        Args:
            function (Callable[..., None]): The function that failed.
            path (str): The path it failed on.
            info (Tuple[Type[BaseException], BaseException, Optional[TracebackType]]): The ``exc_info`` of the error.
        """
        self._clear_read_only(function, path, info[1])

    def _is_mine(self, path: Path) -> bool:
        """Tell whether a path is a worktree folder of this ticket.

        Args:
            path (Path): The path to judge.

        Returns:
            bool: ``True`` when it sits directly in the folder and starts with ``<ticket>-``.
        """
        return path.parent == self.path.resolve() and path.name.startswith(f"{self.ticket}-")

    async def _listed(self) -> List[Path]:
        """List every worktree Git registers, the main checkout included.

        Returns:
            List[Path]: The resolved paths of the registered worktrees.
        """
        text = await self.git.call(["worktree", "list", "--porcelain", "-z"], self.checkout)
        prefix = "worktree "
        listed = [Path(field[len(prefix) :]).resolve() for field in text.split("\0") if field.startswith(prefix)]
        self.logger.debug("Git registers %d worktrees.", len(listed))
        return listed

    async def _discard(self, path: Path) -> bool:
        """Remove one worktree, whether Git registers it or not, and prune what Git keeps.

        Args:
            path (Path): The worktree folder.

        Returns:
            bool: ``True`` when something was there to remove.
        """
        existed = path.exists()
        self.logger.debug("Removing the worktree %s.", path)
        await self.git.probe(["worktree", "remove", "--force", str(path)], self.checkout)
        if path.exists():
            if sys.version_info >= (3, 12):
                shutil.rmtree(path, onexc=self._clear_read_only)
            else:
                shutil.rmtree(path, onerror=self._clear_read_only_info)
        await self.git.probe(["worktree", "prune"], self.checkout)
        return existed

    async def _copy_untracked(self, destination: Path) -> int:
        """Copy the untracked files that are not ignored from the checkout into a worktree.

        Args:
            destination (Path): The worktree folder.

        Returns:
            int: The number of files and folders copied.
        """
        raw = await self.git.call_bytes(["ls-files", "--others", "--exclude-standard", "-z"], self.checkout)
        names = [name.decode("utf-8", errors="surrogateescape") for name in raw.split(b"\0") if name]
        for name in names:
            source = self.checkout / name
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir() and not source.is_symlink():
                shutil.copytree(source, target, symlinks=True, dirs_exist_ok=True)
            else:
                shutil.copy2(source, target, follow_symlinks=False)
        self.logger.debug("Copied %d untracked entries into %s.", len(names), destination)
        return len(names)

    async def _copy_tracked(self, destination: Path, task: str) -> None:
        """Apply the tracked changes of the checkout to a worktree.

        Args:
            destination (Path): The worktree folder.
            task (str): The identifier of the task.

        Notes:
            - The patch is a file beside the worktrees, deleted as soon as it is applied.
        """
        patch = await self.git.call_bytes(["diff", "--binary", "HEAD"], self.checkout)
        if not patch:
            self.logger.debug("The checkout has no tracked change to copy.")
            return
        patch_file = self.path / f"{self.ticket}-{task}.patch"
        try:
            patch_file.write_bytes(patch)
            await self.git.call(["apply", "--binary", str(patch_file)], destination)
        finally:
            patch_file.unlink(missing_ok=True)
        self.logger.debug("Applied the tracked changes of %s to %s.", self.checkout, destination)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Return the folder that holds the worktrees, beside the checkout.

        Returns:
            Path: ``.<checkout name>-hscaffold`` in the checkout's parent folder.
        """
        return self.checkout.parent / f".{self.checkout.name}{self.SUFFIX}"

    def worktree_path(self, task: str) -> Path:
        """Return the path of one task's worktree.

        Args:
            task (str): The identifier of the task.

        Returns:
            Path: The folder ``<ticket>-<task>`` in the worktree folder.
        """
        return self.path / f"{self.ticket}-{task}"

    async def paths(self) -> List[Path]:
        """List the worktrees of this ticket that Git registers.

        Returns:
            List[Path]: The resolved, sorted paths of the worktrees under the folder.
        """
        listed = await self._listed()
        found = sorted(path for path in listed if self._is_mine(path))
        self.logger.debug("Git lists %d worktrees of %s.", len(found), self.ticket)
        return found

    async def create(self, task: str) -> Worktree:
        """Create one task's worktree, with the uncommitted work of the checkout copied into it.

        Args:
            task (str): The identifier of the task.

        Returns:
            Worktree: The worktree, with its starting commit and its base tree.

        Raises:
            SEWorktreeGitFailedError: If Git fails or a file cannot be copied. The partial worktree is removed.
        """
        target = self.worktree_path(task)
        if target.exists() or target.resolve() in (await self._listed()):
            self.logger.warning("Removing the leftover worktree %s.", target)
            await self._discard(target)
        self.path.mkdir(parents=True, exist_ok=True)
        try:
            await self.git.call(["worktree", "add", "--detach", str(target), "HEAD"], self.checkout)
            await self._copy_tracked(target, task)
            await self._copy_untracked(target)
            await self.git.call(["add", "-A"], target)
            start_commit = (await self.git.call(["rev-parse", "HEAD"], target)).strip()
            base_tree = (await self.git.call(["write-tree"], target)).strip()
        except (SEWorktreeGitFailedError, OSError) as error:
            self.logger.error("Cannot create the worktree %s (%s).", target, type(error).__name__)
            await self._discard(target)
            raise SEWorktreeGitFailedError(
                f"Cannot create the worktree {target}.",
                self.ACTION,
            ) from error
        worktree = Worktree(
            ticket=self.ticket,
            task=task,
            path=target.resolve(),
            start_commit=start_commit,
            base_tree=base_tree,
        )
        self.logger.info("Created the worktree %s at %s.", target, start_commit)
        return worktree

    async def remove(self, worktree: Worktree) -> None:
        """Remove one worktree, doing nothing more when it is already gone.

        Args:
            worktree (Worktree): The worktree to remove.
        """
        if await self._discard(worktree.path):
            self.logger.info("Removed the worktree %s.", worktree.path)
        else:
            self.logger.debug("The worktree %s is already gone.", worktree.path)

    async def remove_all(self) -> int:
        """Remove every worktree of this ticket, registered by Git or left over by a killed run.

        Returns:
            int: The number of worktrees removed.

        Notes:
            - The folder itself is deleted when it is empty.
            - A second call removes nothing and returns ``0``.
        """
        found = set(await self.paths())
        if self.path.is_dir():
            found.update(
                child.resolve()
                for child in self.path.iterdir()
                if child.is_dir() and child.name.startswith(f"{self.ticket}-")
            )
        for path in sorted(found):
            self.logger.warning("Removing the worktree %s.", path)
            await self._discard(path)
        await self.git.probe(["worktree", "prune"], self.checkout)
        if self.path.is_dir() and not any(self.path.iterdir()):
            self.path.rmdir()
        self.logger.info("Removed %d worktrees of %s.", len(found), self.ticket)
        return len(found)
