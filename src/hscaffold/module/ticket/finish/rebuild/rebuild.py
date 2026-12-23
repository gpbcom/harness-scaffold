"""The one commit of a ticket, rebuilt on the development branch in a temporary worktree."""

from __future__ import annotations

# Standard library imports
import shlex
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, NoReturn, Optional, Sequence

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandError
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.model.engine.orchestrator.run.command.enums import FixedCommandStatus
from hscaffold.model.extension.pack.merge.enums import MergeKind
from hscaffold.model.extension.pack.merge.file.file import MergeableFile
from hscaffold.module.ticket.finish.exception import (
    SETicketFinishConflict,
    SETicketFinishNoChange,
    SETicketFinishRegenerationFailed,
)
from hscaffold.module.ticket.group.exception import SETicketGroupMergeConflict
from hscaffold.module.ticket.group.merge.merge import MergeableMerge
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet


class FinishRebuild:
    """The one commit of a ticket, made on the development branch without touching the main checkout.

    Attributes:
        FOLDER_SUFFIX (ClassVar[str]): The suffix of the folder that holds the temporary worktrees.
        REMOTE (ClassVar[str]): The remote whose development branch is the base.
        LITERAL (ClassVar[Dict[str, str]]): The variables that make Git read every path literally.
        root (Path): The main checkout.
        ticket_id (str): The ticket.
        branch (str): The branch that receives the commit.
        development_branch (str): The development branch.
        mergeable (MergeableFileSet): The files that merge without a conflict.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the class.

    Notes:
        - **The main checkout's HEAD, index and files never change.** Nothing is stashed, reset, rebased or pushed.
        - The temporary worktree sits beside the checkout, and is removed whatever happens.
    """

    FOLDER_SUFFIX: ClassVar[str] = "-finish"
    REMOTE: ClassVar[str] = "origin"
    LITERAL: ClassVar[Dict[str, str]] = {"GIT_LITERAL_PATHSPECS": "1"}

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        branch: str,
        development_branch: str,
        mergeable: MergeableFileSet,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the rebuild.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket.
            branch (str): The branch that receives the commit.
            development_branch (str): The development branch.
            mergeable (MergeableFileSet): The files that merge without a conflict.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.ticket_id = ticket_id
        self.branch = branch
        self.development_branch = development_branch
        self.mergeable = mergeable
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _exists(self, path: Path) -> bool:
        """Tell whether a file or a symbolic link is at a path.

        Args:
            path (Path): The path to look at.

        Returns:
            bool: ``True`` when something other than a folder is there.
        """
        return path.is_symlink() or path.is_file()

    def _refuse(self, path: str, origin: Optional[SETicketGroupMergeConflict] = None) -> NoReturn:
        """Refuse a path that no rule merges.

        Args:
            path (str): The conflicting path.
            origin (Optional[SETicketGroupMergeConflict]): The failed merge, when a list could not be merged.

        Raises:
            SETicketFinishConflict: Always.
        """
        self.logger.error("The file %s of %s conflicts with the development branch.", path, self.ticket_id)
        raise SETicketFinishConflict(
            f"The file {path} conflicts with the development branch {self.development_branch}.",
            f"Merge {path} by hand, then finish the ticket again.",
        ) from origin

    def _write(self, target: Path, text: str) -> None:
        """Write a merged text in the worktree, never through a symbolic link.

        Args:
            target (Path): The file of the worktree.
            text (str): The text, decoded with ``surrogateescape``.
        """
        if target.is_symlink():
            target.unlink()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8", errors="surrogateescape"))
        self.logger.debug("Wrote %s.", target)

    def _copy(self, source: Path, target: Path) -> None:
        """Copy a file of the checkout into the worktree, or remove it when the checkout removed it.

        Args:
            source (Path): The file of the checkout.
            target (Path): The file of the worktree.
        """
        target.unlink(missing_ok=True)
        if not self._exists(source):
            self.logger.debug("Removed %s.", target)
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source, target, follow_symlinks=False)
        self.logger.debug("Copied %s.", source)

    async def _verify(self, reference: str) -> bool:
        """Tell whether Git resolves a reference.

        Args:
            reference (str): The reference or object to resolve.

        Returns:
            bool: ``True`` when it exists.

        Raises:
            SEGitError: If Git cannot run.
        """
        code, _ = await self.git.probe(["rev-parse", "--verify", "-q", reference], self.root)
        self.logger.debug("The reference %s resolves: %s.", reference, code == 0)
        return code == 0

    async def _blob(self, revision: str, path: str) -> Optional[str]:
        """Read the object id of a file at a revision.

        Args:
            revision (str): The revision.
            path (str): The path of the file.

        Returns:
            Optional[str]: The object id, or ``None`` when the revision has no such file.

        Raises:
            SEGitError: If Git fails.
        """
        reference = f"{revision}:{path}"
        if not await self._verify(reference):
            self.logger.debug("The revision %s has no file %s.", revision, path)
            return None
        return (await self.git.call(["rev-parse", reference], self.root)).strip()

    async def _text(self, revision: str, path: str) -> str:
        """Read the text of a file at a revision.

        Args:
            revision (str): The revision.
            path (str): The path of the file.

        Returns:
            str: The text, empty when the revision has no such file.

        Raises:
            SEGitError: If Git fails.
        """
        if await self._blob(revision, path) is None:
            self.logger.debug("The text of %s at %s is empty.", path, revision)
            return ""
        return await self.git.call(["show", f"{revision}:{path}"], self.root)

    async def _merge(
        self, entry: MergeableFile, path: str, merge_base: str, base: str, source: Path, target: Path
    ) -> None:
        """Merge the ticket's lines of a list file into the development branch's.

        Args:
            entry (MergeableFile): The mergeable entry of the file.
            path (str): The path of the file.
            merge_base (str): The commit both sides started from.
            base (str): The base of the commit.
            source (Path): The file of the checkout.
            target (Path): The file of the worktree.

        Raises:
            SETicketFinishConflict: If a line of the list was changed or removed.
            SEGitError: If Git fails.
        """
        if not self._exists(source):
            if await self._blob(merge_base, path) != await self._blob(base, path):
                self._refuse(path)
            target.unlink(missing_ok=True)
            self.logger.debug("Removed the list file %s.", path)
            return
        ticket = source.read_bytes().decode("utf-8", errors="surrogateescape")
        try:
            merged = MergeableMerge().merge(
                entry, await self._text(merge_base, path), await self._text(base, path), ticket
            )
        except SETicketGroupMergeConflict as error:
            self._refuse(path, error)
        self._write(target, merged)
        self.logger.debug("Merged the list file %s.", path)

    async def _place(self, path: str, merge_base: str, base: str, folder: Path) -> Optional[str]:
        """Bring one file of the ticket into the worktree.

        Args:
            path (str): The path of the file.
            merge_base (str): The commit both sides started from.
            base (str): The base of the commit.
            folder (Path): The worktree.

        Returns:
            Optional[str]: The command that writes the file again, ``None`` when it is not generated.

        Raises:
            SETicketFinishConflict: If no rule merges the two sides.
            SETicketFinishRegenerationFailed: If a generated file names no command.
            SEGitError: If Git fails.
        """
        source = self.root / path
        target = folder / path
        entry = self.mergeable.match(path)
        if entry is not None and entry.kind is MergeKind.GENERATED:
            if entry.command is None:
                self.logger.error("The generated file %s has no command.", path)
                raise SETicketFinishRegenerationFailed(
                    f"The generated file {path} has no command to write it again.",
                    f"Name the command of {entry.pattern}, then finish the ticket again.",
                )
            self.logger.debug("The file %s is written again by its command.", path)
            return entry.command
        if entry is not None:
            await self._merge(entry, path, merge_base, base, source, target)
            return None
        ours = await self._blob(base, path)
        if await self._blob(merge_base, path) != ours:
            theirs = None
            if self._exists(source):
                theirs = (await self.git.call(["hash-object", "--", path], self.root)).strip()
            if theirs != ours:
                self._refuse(path)
        self._copy(source, target)
        self.logger.debug("Placed %s in the worktree.", path)
        return None

    async def _regenerate(self, command: str, folder: Path) -> None:
        """Run the command of a generated file in the worktree, without a shell.

        Args:
            command (str): The command line.
            folder (Path): The worktree.

        Raises:
            SETicketFinishRegenerationFailed: If the command cannot run or does not succeed.
        """
        cause = f"The command {command!r} did not write its generated file again."
        action = "Run the command by hand, correct it, then finish the ticket again."
        try:
            run = FixedCommandFactory(shlex.split(command), folder).create()
            await run.execute()
        except (SEFixedCommandError, ValueError) as error:
            self.logger.error("A generation command cannot run (%s).", type(error).__name__)
            raise SETicketFinishRegenerationFailed(cause, action) from error
        if run.result is None or run.result.status is not FixedCommandStatus.DONE:
            self.logger.error("A generation command of %s failed.", self.ticket_id)
            raise SETicketFinishRegenerationFailed(cause, action)
        self.logger.debug("Ran a generation command of %s.", self.ticket_id)

    async def _commit(self, base: str, paths: List[str], message: str, folder: Path) -> str:
        """Stage the files in the worktree and make the commit.

        Args:
            base (str): The base of the commit.
            paths (List[str]): The files of the ticket.
            message (str): The commit message.
            folder (Path): The worktree.

        Returns:
            str: The full sha of the commit.

        Raises:
            SETicketFinishNoChange: If the files do not differ from the base.
            SEGitError: If Git fails.
        """
        staged = [path for path in paths if self._exists(folder / path) or await self._blob(base, path)]
        if staged:
            await self.git.call(["add", "-A", "--", *staged], folder, self.LITERAL)
        code, _ = await self.git.probe(["diff", "--cached", "--quiet"], folder)
        if code == 0:
            self.logger.error("No file of %s differs from the base.", self.ticket_id)
            raise SETicketFinishNoChange(
                f"No file of {self.ticket_id} differs from {base}.",
                "Change a file of the ticket, then finish it again.",
            )
        await self.git.call(["commit", "-q", "-m", message], folder)
        commit = (await self.git.call(["rev-parse", "HEAD"], folder)).strip()
        self.logger.debug("Committed %d files in the worktree.", len(staged))
        return commit

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self) -> Path:
        """Return the temporary worktree, beside the checkout.

        Returns:
            Path: The folder, never in the system's temporary folder or ``.git``.
        """
        return self.root.parent / (self.root.name + self.FOLDER_SUFFIX) / self.ticket_id

    async def base(self) -> str:
        """Fetch the development branch and name the base of the commit.

        Returns:
            str: The remote development branch when it exists, else the local one.

        Raises:
            SEGitError: If Git fails.
        """
        code, _ = await self.git.probe(["remote", "get-url", self.REMOTE], self.root)
        if code == 0:
            await self.git.call(["fetch", "-q", self.REMOTE, self.development_branch], self.root)
        remote = f"{self.REMOTE}/{self.development_branch}"
        base = remote if await self._verify(f"refs/remotes/{remote}") else self.development_branch
        self.logger.debug("The base of %s is %s.", self.ticket_id, base)
        return base

    async def existing(self, base: str) -> Optional[str]:
        """Find the commit of the ticket already at the tip of its branch.

        Args:
            base (str): The base of the commit.

        Returns:
            Optional[str]: The full sha, or ``None`` when the branch holds no commit of the ticket.

        Raises:
            SEGitError: If Git fails.
        """
        reference = f"refs/heads/{self.branch}"
        if not await self._verify(reference):
            self.logger.debug("The branch %s does not exist.", self.branch)
            return None
        tip = (await self.git.call(["rev-parse", reference], self.root)).strip()
        subject = (await self.git.call(["log", "-1", "--format=%s", tip], self.root)).strip()
        if subject != self.ticket_id and not subject.startswith(f"{self.ticket_id}:"):
            self.logger.debug("The tip of %s is not a commit of %s.", self.branch, self.ticket_id)
            return None
        code, error = await self.git.probe(["merge-base", "--is-ancestor", tip, base], self.root)
        if code not in (0, 1):
            self.logger.error("Git cannot compare %s with %s.", self.branch, base)
            raise SEGitError(f"Git cannot compare {self.branch} with {base}: {error.strip()}", GitProcess.ACTION)
        self.logger.debug("The commit %s is in the base: %s.", tip, code == 0)
        return None if code == 0 else tip

    async def build(self, base: str, files: Sequence[str], message: str) -> str:
        """Make the one commit of the ticket on the base and move the branch to it.

        Args:
            base (str): The base of the commit.
            files (Sequence[str]): The files of the ticket, relative to the checkout.
            message (str): The commit message.

        Returns:
            str: The full sha of the commit.

        Raises:
            SETicketFinishNoChange: If no file is given, or none differs from the base.
            SETicketFinishConflict: If no rule merges the two sides of a file.
            SETicketFinishRegenerationFailed: If a generated file cannot be written again.
            SEGitError: If Git fails.
        """
        if not files:
            self.logger.error("The ticket %s has no file to commit.", self.ticket_id)
            raise SETicketFinishNoChange(
                f"No file of {self.ticket_id} changed.",
                "Change a file of the ticket, then finish it again.",
            )
        await self.remove()
        folder = self.folder()
        folder.parent.mkdir(parents=True, exist_ok=True)
        paths = sorted(set(files))
        try:
            await self.git.call(["worktree", "add", "-q", "--detach", str(folder), base], self.root)
            merge_base = (await self.git.call(["merge-base", "HEAD", base], self.root)).strip()
            commands: List[str] = []
            for path in paths:
                command = await self._place(path, merge_base, base, folder)
                if command and command not in commands:
                    commands.append(command)
            for command in commands:
                await self._regenerate(command, folder)
            commit = await self._commit(base, paths, message, folder)
            await self.git.call(["update-ref", f"refs/heads/{self.branch}", commit], self.root)
        finally:
            await self.remove()
        self.logger.info("Made the commit %s of %s on %s.", commit, self.ticket_id, self.branch)
        return commit

    async def remove(self) -> None:
        """Remove the temporary worktree and its registration, when one is left.

        Raises:
            SEGitError: If Git cannot prune the registrations.
        """
        folder = self.folder()
        await self.git.probe(["worktree", "remove", "--force", str(folder)], self.root)
        if folder.is_dir():
            shutil.rmtree(folder)
        await self.git.call(["worktree", "prune"], self.root)
        if folder.parent.is_dir() and not any(folder.parent.iterdir()):
            folder.parent.rmdir()
        self.logger.debug("Removed the temporary worktree %s.", folder)
