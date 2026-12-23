from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.worktree.keep.keep import WorktreeKeep
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree


class WorktreeFolder:
    """The folder beside the main checkout that holds the worktrees of one ticket's run.

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of the folder's name, after the checkout's name.
        ACTION (ClassVar[str]): The action a failed worktree suggests.
        checkout (Path): The resolved main checkout.
        ticket (str): The identifier of the ticket.
        git (GitProcess): The Git runner.
        tree (FileTree): What removes a worktree's folder, read-only files included.
        keep (WorktreeKeep): The marks of the worktrees kept because their task is not integrated.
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
        self.tree = FileTree()
        self.keep = WorktreeKeep(self.path, ticket)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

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
            self.tree.remove(path)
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
            SEGitError: If Git fails or a file cannot be copied. The partial worktree is removed.
        """
        target = self.worktree_path(task)
        self.keep.release(task)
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
        except (SEGitError, OSError) as error:
            self.logger.error("Cannot create the worktree %s (%s).", target, type(error).__name__)
            await self._discard(target)
            raise SEGitError(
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
        self.keep.release(worktree.task)
        if await self._discard(worktree.path):
            self.logger.info("Removed the worktree %s.", worktree.path)
        else:
            self.logger.debug("The worktree %s is already gone.", worktree.path)

    async def remove_all(self) -> int:
        """Remove every worktree of this ticket, registered by Git or left over by a killed run.

        Returns:
            int: The number of worktrees removed.

        Notes:
            - A worktree that ``keep`` marks stays in place, with its marker.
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
        removed = 0
        for path in sorted(found):
            if self.keep.is_kept(path):
                self.logger.warning("Kept the worktree %s of a task not integrated.", path)
                continue
            self.logger.warning("Removing the worktree %s.", path)
            await self._discard(path)
            removed += 1
        await self.git.probe(["worktree", "prune"], self.checkout)
        if self.path.is_dir() and not any(self.path.iterdir()):
            self.path.rmdir()
        self.logger.info("Removed %d worktrees of %s.", removed, self.ticket)
        return removed
