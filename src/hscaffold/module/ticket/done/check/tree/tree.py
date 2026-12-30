from __future__ import annotations

# Standard library imports
import os
import shutil
import stat
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.run.scratch.exception import SEScratchFolderError
from hscaffold.engine.orchestrator.run.scratch.scratch import ScratchFolder
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree


class DoneTree:
    """The clean tree of one ticket's own changes, merged onto the development branch when it can be.

    Attributes:
        TASK (ClassVar[str]): The task name of the tree, which gives its folder.
        REMOTE (ClassVar[str]): The name of the remote that holds the development branch.
        NULL_ID (ClassVar[str]): The object id of a tree not built yet.
        ACTION (ClassVar[str]): The action a failed build suggests.
        checkout (Path): The resolved main checkout.
        ticket (str): The identifier of the ticket.
        branch (str): The development branch, such as ``develop``.
        base (Optional[str]): ``origin/<branch>`` once the tree is merged onto it, else ``None``.
        reason (str): Why the merge check does not apply, or a remark such as a failed fetch, else empty.
        conflicts (List[str]): The sorted relative POSIX paths the merge cannot apply.
        changed (List[str]): The sorted relative POSIX paths the ticket changes.
        start_commit (str): The commit the tree starts at.
        base_tree (str): The tree of the starting commit.
        folder (WorktreeFolder): The folder that holds the tree.
        git (GitProcess): The Git runner.
        scratch (ScratchFolder): The folder of the temporary files of the checks, beside the tree.
        logger (Logger): The logger of the tree.

    Notes:
        - **Nothing here commits, nor moves the HEAD or the index of the main checkout.**
        - The own files are copied from the checkout into a detached worktree, staged there, then applied with a
          three-way merge onto the development branch's reference.
        - A conflict raises nothing: it is read from ``conflicts``.
    """

    TASK: ClassVar[str] = "done-check"
    REMOTE: ClassVar[str] = "origin"
    NULL_ID: ClassVar[str] = "0" * 40
    ACTION: ClassVar[str] = "Check that Git is installed and that the checkout is clean enough to copy, then run again."

    def __init__(self, checkout: Path, ticket: str, branch: str, logger: Optional[Logger] = None) -> None:
        """Create the tree handle.

        Args:
            checkout (Path): The main checkout.
            ticket (str): The identifier of the ticket.
            branch (str): The development branch, such as ``develop``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.checkout = checkout.resolve()
        self.ticket = ticket
        self.branch = branch
        self.base: Optional[str] = None
        self.reason = ""
        self.conflicts: List[str] = []
        self.changed: List[str] = []
        self.start_commit = self.NULL_ID
        self.base_tree = self.NULL_ID
        self.folder = WorktreeFolder(checkout, ticket)
        self.git = GitProcess()
        self.scratch = ScratchFolder(self.path)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _names(self, raw: bytes) -> List[str]:
        """Split the output of a ``-z`` Git call into relative paths.

        Args:
            raw (bytes): The raw output.

        Returns:
            List[str]: The paths, decoded as UTF-8 with ``surrogateescape``.
        """
        return [name.decode("utf-8", errors="surrogateescape") for name in raw.split(b"\0") if name]

    def _unlink(self, path: Path) -> None:
        """Delete one file or link, read-only ones included.

        Args:
            path (Path): The file to delete.
        """
        try:
            path.unlink()
        except PermissionError:
            self.logger.debug("Making %s writable before deleting it.", path)
            path.chmod(stat.S_IWRITE | stat.S_IREAD)
            path.unlink()

    def _worktree(self) -> Worktree:
        """Describe the tree for ``WorktreeFolder``.

        Returns:
            Worktree: The tree, with its starting commit and its base tree.
        """
        return Worktree(
            ticket=self.ticket,
            task=self.TASK,
            path=self.path.resolve(),
            start_commit=self.start_commit,
            base_tree=self.base_tree,
        )

    def _failed(self, changed: Sequence[str], stderr: str, unmerged: Sequence[str]) -> List[str]:
        """Name the files a failed apply could not merge.

        Args:
            changed (Sequence[str]): The files the ticket changes.
            stderr (str): The error output of ``git apply``.
            unmerged (Sequence[str]): The files Git lists as unmerged.

        Returns:
            List[str]: The unmerged files, else the changed files the errors name, else every changed file.
        """
        if unmerged:
            self.logger.debug("Git lists %d unmerged files.", len(unmerged))
            return sorted(unmerged)
        lines = [line.removeprefix("error: ").removeprefix("patch failed: ") for line in stderr.splitlines()]
        named = sorted(path for path in changed if any(line.startswith(f"{path}:") for line in lines))
        self.logger.debug("The errors of Git name %d of %d changed files.", len(named), len(changed))
        return named if named else sorted(changed)

    def _empty_scratch(self) -> None:
        """Delete the scratch folder of the tree, one a killed run left included, never raising.

        Notes:
            The folder belongs to the tree, while ``ScratchFolder.remove()`` only deletes what its own instance made.
        """
        try:
            shutil.rmtree(self.scratch.path)
        except FileNotFoundError:
            self.logger.debug("No scratch folder %s is left to delete.", self.scratch.path)
        except OSError as error:
            self.logger.warning("Cannot delete the folder %s (%s).", self.scratch.path, type(error).__name__)
        else:
            self.logger.info("Deleted the scratch folder %s left by another run.", self.scratch.path)

    async def _reference(self) -> Optional[str]:
        """Fetch the development branch and return its reference.

        Returns:
            Optional[str]: The reference, or ``None`` with ``reason`` saying why there is none.
        """
        remotes = (await self.git.call(["remote"], self.checkout)).split()
        if self.REMOTE not in remotes:
            self.reason = f"The checkout has no remote {self.REMOTE}."
            self.logger.debug("%s", self.reason)
            return None
        reference = f"refs/remotes/{self.REMOTE}/{self.branch}"
        refspec = f"+refs/heads/{self.branch}:{reference}"
        code, _ = await self.git.probe(["fetch", "--quiet", self.REMOTE, refspec], self.checkout)
        known, _ = await self.git.probe(["rev-parse", "--verify", "--quiet", reference], self.checkout)
        if known != 0:
            self.reason = f"The reference {self.REMOTE}/{self.branch} does not exist."
            self.logger.warning("%s", self.reason)
            return None
        if code != 0:
            self.reason = f"Cannot fetch {self.REMOTE}/{self.branch}, so the last known one is used."
            self.logger.warning("%s", self.reason)
        return reference

    async def _start_at(self, head: str, reference: Optional[str]) -> str:
        """Choose the commit the tree starts at, and set ``base`` when there is a merge base.

        Args:
            head (str): The commit of the checkout's ``HEAD``.
            reference (Optional[str]): The reference of the development branch.

        Returns:
            str: The merge base of ``HEAD`` and the reference, or ``HEAD`` when there is no base.
        """
        if reference is None:
            return head
        code, _ = await self.git.probe(["merge-base", "HEAD", reference], self.checkout)
        if code != 0:
            self.reason = f"HEAD and {self.REMOTE}/{self.branch} have no merge base."
            self.logger.warning("%s", self.reason)
            return head
        self.base = f"{self.REMOTE}/{self.branch}"
        return (await self.git.call(["merge-base", "HEAD", reference], self.checkout)).strip()

    async def _copy_own(self, own_files: Sequence[str]) -> None:
        """Copy the own files from the checkout into the tree, and delete the ones the checkout no longer has.

        Args:
            own_files (Sequence[str]): The relative POSIX paths of files or folders.
        """
        if not own_files:
            self.logger.debug("There is no own file to copy.")
            return
        listing = ["--literal-pathspecs", "ls-files", "--cached", "--others", "--exclude-standard", "-z"]
        present = self._names(await self.git.call_bytes([*listing, "--", *own_files], self.checkout))
        copied = 0
        for name in sorted(set(present)):
            source = self.checkout / name
            if not os.path.lexists(source):
                continue
            target = self.path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if os.path.lexists(target):
                self._unlink(target)
            shutil.copy2(source, target, follow_symlinks=False)
            copied += 1
        tracked = ["--literal-pathspecs", "ls-tree", "-r", "-z", "--name-only", self.start_commit, "--", *own_files]
        deleted = 0
        for name in self._names(await self.git.call_bytes(tracked, self.path)):
            if not os.path.lexists(self.checkout / name) and os.path.lexists(self.path / name):
                self._unlink(self.path / name)
                deleted += 1
        self.logger.debug("Copied %d own files and deleted %d.", copied, deleted)

    async def _merge(self, reference: str) -> None:
        """Apply the staged own changes onto the development branch's reference.

        Args:
            reference (str): The reference of the development branch.

        Notes:
            - The patch is a file beside the tree, deleted whatever happens.
            - A patch that does not apply fills ``conflicts``.
        """
        arguments = ["diff", "--cached", "--binary", "--full-index", "--no-renames", "--no-color", "--no-ext-diff"]
        patch = await self.git.call_bytes([*arguments, "--src-prefix=a/", "--dst-prefix=b/"], self.path)
        patch_file = self.folder.path / f"{self.ticket}-{self.TASK}.patch"
        try:
            patch_file.write_bytes(patch)
            await self.git.call(["checkout", "--quiet", "--force", "--detach", reference], self.path)
            if not patch:
                self.logger.debug("The patch is empty, so there is nothing to apply.")
                return
            code, stderr = await self.git.probe(["apply", "--3way", "--binary", str(patch_file)], self.path)
            if code == 0:
                self.logger.debug("The own changes apply onto %s.", reference)
                return
            raw = await self.git.call_bytes(["diff", "--name-only", "--diff-filter=U", "-z"], self.path)
            self.conflicts = self._failed(self.changed, stderr, self._names(raw))
            self.logger.warning("The own changes conflict with %s in %d files.", reference, len(self.conflicts))
        finally:
            patch_file.unlink(missing_ok=True)

    async def _forget(self) -> None:
        """Remove the partial tree after a failure, ignoring a second failure."""
        try:
            await self.remove()
        except SEGitError as error:
            self.logger.warning("Cannot remove the partial tree %s (%s).", self.path, type(error).__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def path(self) -> Path:
        """Return the folder of the tree.

        Returns:
            Path: The worktree folder of the ``done-check`` task, beside the checkout.
        """
        return self.folder.worktree_path(self.TASK)

    async def build(self, own_files: Sequence[str]) -> None:
        """Build the tree from the own files, and the scratch folder beside it.

        Args:
            own_files (Sequence[str]): Relative POSIX paths of files or of folders.

        Raises:
            SEGitError: If Git fails or a file cannot be copied. The partial tree is removed.
            SEScratchFolderError: When the scratch folder cannot be made. The partial tree is removed.
        """
        self.base = None
        self.reason = ""
        self.conflicts = []
        self.changed = []
        try:
            await self.remove()
            reference = await self._reference()
            head = (await self.git.call(["rev-parse", "HEAD"], self.checkout)).strip()
            start = await self._start_at(head, reference)
            self.folder.path.mkdir(parents=True, exist_ok=True)
            await self.git.call(["worktree", "add", "--detach", str(self.path), start], self.checkout)
            self.start_commit = start
            self.scratch.create()
            self.base_tree = (await self.git.call(["rev-parse", f"{start}^{{tree}}"], self.path)).strip()
            await self._copy_own(own_files)
            await self.git.call(["add", "-A"], self.path)
            raw = await self.git.call_bytes(["diff", "--cached", "--no-renames", "--name-only", "-z"], self.path)
            self.changed = sorted(self._names(raw))
            if self.base is not None and reference is not None:
                await self._merge(reference)
        except SEGitError as error:
            self.logger.error("Git failed while building the tree %s (%s).", self.path, type(error).__name__)
            await self._forget()
            raise
        except SEScratchFolderError as error:
            self.logger.error("No scratch folder for the tree %s (%s).", self.path, type(error).__name__)
            await self._forget()
            raise
        except OSError as error:
            self.logger.error("Cannot build the tree %s (%s).", self.path, type(error).__name__)
            await self._forget()
            raise SEGitError(f"Cannot build the tree {self.path}.", self.ACTION) from error
        self.logger.info("Built the tree %s with %d changed files.", self.path, len(self.changed))

    async def remove(self) -> None:
        """Remove the tree and its scratch folder, doing nothing when there is none.

        Raises:
            SEGitError: If Git cannot remove the tree. The scratch folder is removed all the same.
        """
        try:
            await self.folder.remove(self._worktree())
        finally:
            self.scratch.remove()
            self._empty_scratch()
        try:
            if self.folder.path.is_dir() and not any(self.folder.path.iterdir()):
                self.folder.path.rmdir()
        except OSError as error:
            self.logger.warning("Cannot remove the folder %s (%s).", self.folder.path, type(error).__name__)
