"""The one fix-up commit of a finished ticket, on its own branch and without rewriting what was pushed."""

from __future__ import annotations

# Standard library imports
import os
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
from hscaffold.module.ticket.finish.fixup.exception import SETicketFixupConflict
from hscaffold.module.ticket.group.exception import SETicketGroupMergeConflict
from hscaffold.module.ticket.group.merge.merge import MergeableMerge
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet


class FixupCommit:
    """The one fix-up commit of a finished ticket on its branch, never rewriting the commits already pushed.

    Attributes:
        MESSAGE (ClassVar[str]): The message of the fix-up commit.
        MERGE_MESSAGE (ClassVar[str]): The message of the merge of the development branch.
        FOLDER_SUFFIX (ClassVar[str]): The suffix of the folder that holds the temporary worktrees.
        REMOTE (ClassVar[str]): The remote whose branches are compared.
        ENVIRONMENT (ClassVar[Dict[str, str]]): The variables that turn ``core.autocrlf`` off and make Git read
            every path literally.
        root (Path): The main checkout.
        checkout (Path): Where the fix is: the main checkout or the ticket's own worktree.
        ticket_id (str): The ticket.
        branch (str): The ticket's branch.
        development_branch (str): The development branch.
        mergeable (MergeableFileSet): The files that merge without a conflict.
        git (GitProcess): The Git runner.
        logger (Logger): The logger of the class.

    Notes:
        - **The main checkout's HEAD, index and files never change.** Nothing is stashed, reset, rebased or forced.
        - The temporary worktree sits beside the main checkout, and ``remove()`` takes it away.
    """

    MESSAGE: ClassVar[str] = "{ticket}: {subject}"
    MERGE_MESSAGE: ClassVar[str] = "Merge {development} into {branch}"
    FOLDER_SUFFIX: ClassVar[str] = "-fixup"
    REMOTE: ClassVar[str] = "origin"
    ENVIRONMENT: ClassVar[Dict[str, str]] = {
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": "core.autocrlf",
        "GIT_CONFIG_VALUE_0": "false",
        "GIT_LITERAL_PATHSPECS": "1",
    }

    def __init__(
        self,
        root: Path,
        checkout: Path,
        ticket_id: str,
        branch: str,
        development_branch: str,
        mergeable: MergeableFileSet,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the fix-up commit.

        Args:
            root (Path): The main checkout.
            checkout (Path): Where the fix is: the main checkout or the ticket's own worktree.
            ticket_id (str): The ticket.
            branch (str): The ticket's branch.
            development_branch (str): The development branch.
            mergeable (MergeableFileSet): The files that merge without a conflict.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.checkout = checkout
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

    def _content(self, path: Path) -> Optional[bytes]:
        """Read the bytes Git would store for a file of the checkout.

        Args:
            path (Path): The file.

        Returns:
            Optional[bytes]: The bytes, the target of a symbolic link, or ``None`` when no file is there.
        """
        if path.is_symlink():
            self.logger.debug("Read the target of the link %s.", path)
            return os.fsencode(os.readlink(path))
        self.logger.debug("Read %s.", path)
        return path.read_bytes() if path.is_file() else None

    def _copy(self, source: Path, target: Path) -> None:
        """Copy a file of the checkout into the worktree, or remove it when the checkout removed it.

        Args:
            source (Path): The file of the checkout.
            target (Path): The file of the worktree.

        Notes:
            - The target is removed first, so that nothing is written through a symbolic link.
        """
        if self._exists(target):
            target.unlink()
        if not self._exists(source):
            self.logger.debug("Removed %s.", target)
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source, target, follow_symlinks=False)
        self.logger.debug("Copied %s.", source)

    def _refuse(self, path: str, origin: Optional[SETicketGroupMergeConflict] = None) -> NoReturn:
        """Refuse a conflict no rule resolves.

        Args:
            path (str): The conflicting path.
            origin (Optional[SETicketGroupMergeConflict]): The failed merge, when a list could not be merged.

        Raises:
            SETicketFixupConflict: Always.
        """
        self.logger.error("The file %s of %s conflicts with the development branch.", path, self.ticket_id)
        raise SETicketFixupConflict(
            f"The file {path} conflicts with the development branch {self.development_branch}.",
            f"Merge {self.development_branch} into {self.branch} by hand, then run the fix-up again.",
        ) from origin

    async def _tip(self) -> str:
        """Read the commit at the tip of the ticket's branch.

        Returns:
            str: The full sha.

        Raises:
            SEGitError: If the branch does not exist or Git fails.
        """
        return (await self.git.call(["rev-parse", "--verify", f"refs/heads/{self.branch}"], self.root)).strip()

    async def _resolves(self, reference: str) -> bool:
        """Tell whether Git resolves a reference.

        Args:
            reference (str): The reference.

        Returns:
            bool: ``True`` when it exists.

        Raises:
            SEGitError: If Git cannot run.
        """
        code, _ = await self.git.probe(["rev-parse", "--verify", "-q", reference], self.root)
        self.logger.debug("The reference %s resolves: %s.", reference, code == 0)
        return code == 0

    async def _blob(self, revision: str, path: str) -> Optional[bytes]:
        """Read the bytes of a file at a revision.

        Args:
            revision (str): The revision.
            path (str): The path of the file.

        Returns:
            Optional[bytes]: The bytes, or ``None`` when the revision has no such file.

        Raises:
            SEGitError: If Git fails.
        """
        listing = await self.git.call(["ls-tree", "-z", revision, "--", path], self.root, self.ENVIRONMENT)
        fields = listing.split("\t", 1)[0].split()
        if len(fields) != 3 or fields[1] != "blob":
            self.logger.debug("The revision %s has no file %s.", revision, path)
            return None
        return await self.git.call_bytes(["cat-file", "blob", fields[2]], self.root)

    async def _find(self, subject: str, included: str, excluded: List[str]) -> Optional[str]:
        """Find the fix-up commit among those of one reference and not of the others.

        Args:
            subject (str): The subject of the fix-up.
            included (str): The reference whose commits are read.
            excluded (List[str]): The references whose commits are left out, ignored when they do not exist.

        Returns:
            Optional[str]: The full sha, or ``None`` when no commit has the message.

        Raises:
            SEGitError: If Git fails.
        """
        if not await self._resolves(included):
            self.logger.debug("There is no commit to read on %s.", included)
            return None
        arguments = ["log", "-z", "--format=%H%n%B", included]
        arguments += [f"^{reference}" for reference in excluded if await self._resolves(reference)]
        message = self.message(subject)
        for entry in (await self.git.call(arguments, self.root)).split("\0"):
            sha, _, body = entry.partition("\n")
            if body.strip() == message:
                self.logger.debug("The commit %s is the fix-up of %s.", sha, self.ticket_id)
                return sha
        self.logger.debug("No fix-up of %s is on %s.", self.ticket_id, included)
        return None

    async def _own(self) -> bool:
        """Tell whether the fix is in the ticket's own worktree, on its branch.

        Returns:
            bool: ``True`` when the branch is checked out in a checkout other than the main one.

        Raises:
            SEGitError: If the main checkout is on the branch, which could not then move without changing it.
        """
        reference = f"refs/heads/{self.branch}"
        _, main = await self._head(self.root)
        if main == reference:
            self.logger.error("The main checkout is on %s.", self.branch)
            raise SEGitError(
                f"The main checkout is on {self.branch}, which the fix-up never changes there.",
                "Check out another branch in the main checkout, then run it again.",
            )
        if self.checkout.resolve() == self.root.resolve():
            self.logger.debug("The fix of %s is in the main checkout.", self.ticket_id)
            return False
        _, head = await self._head(self.checkout)
        self.logger.debug("The checkout of the fix is on %s.", head)
        return head == reference

    async def _head(self, folder: Path) -> List[str]:
        """Read the branch a checkout is on.

        Args:
            folder (Path): The checkout.

        Returns:
            List[str]: The commit and the reference of ``HEAD``, the reference being ``HEAD`` when detached.

        Raises:
            SEGitError: If Git fails.
        """
        output = await self.git.call(["rev-parse", "HEAD", "--symbolic-full-name", "HEAD"], folder)
        self.logger.debug("Read the head of %s.", folder)
        return output.split()

    async def _add_worktree(self, commit: str) -> Path:
        """Make the temporary worktree, detached at a commit.

        Args:
            commit (str): The commit.

        Returns:
            Path: The worktree.

        Raises:
            SEGitError: If Git fails.
        """
        await self.remove()
        folder = self.folder()
        folder.parent.mkdir(parents=True, exist_ok=True)
        await self.git.call(["worktree", "add", "-q", "--detach", str(folder), commit], self.root, self.ENVIRONMENT)
        self.logger.debug("Added the temporary worktree %s.", folder)
        return folder

    async def _resolve(self, folder: Path) -> None:
        """Merge every conflicted file of the worktree by its mergeable rule, and stage it.

        Args:
            folder (Path): The worktree with the unfinished merge.

        Raises:
            SETicketFixupConflict: If no rule resolves a conflict.
            SEGitError: If Git fails.
        """
        listing = await self.git.call(["ls-files", "-u", "-z"], folder)
        stages: Dict[str, Dict[str, str]] = {}
        for record in filter(None, listing.split("\0")):
            details, path = record.split("\t", 1)
            mode, sha, stage = details.split()
            stages.setdefault(path, {})[stage] = sha if mode.startswith("100") else ""
        commands: Dict[str, List[str]] = {}
        for path, sides in stages.items():
            entry = self.mergeable.match(path)
            if entry is None or not sides.get("2") or not sides.get("3"):
                self._refuse(path)
            texts: Dict[str, str] = {}
            for stage in ("1", "2", "3"):
                blob = sides.get(stage)
                content = await self.git.call_bytes(["cat-file", "blob", blob], folder) if blob else b""
                texts[stage] = content.decode("utf-8", errors="surrogateescape")
            try:
                merged = MergeableMerge().merge(entry, texts["1"], texts["3"], texts["2"])
            except SETicketGroupMergeConflict as error:
                self._refuse(path, error)
            (folder / path).write_bytes(merged.encode("utf-8", errors="surrogateescape"))
            if entry.kind is MergeKind.GENERATED and entry.command:
                commands.setdefault(entry.command, []).append(path)
            else:
                await self.git.call(["add", "--", path], folder, self.ENVIRONMENT)
            self.logger.debug("Merged the file %s with no agent.", path)
        for command, paths in commands.items():
            await self._regenerate(command, folder)
            await self.git.call(["add", "-A", "--", *paths], folder, self.ENVIRONMENT)

    async def _regenerate(self, command: str, folder: Path) -> None:
        """Run the command of a generated file in the worktree, without a shell.

        Args:
            command (str): The command line.
            folder (Path): The worktree.

        Raises:
            SETicketFixupConflict: If the command cannot run or does not succeed.
        """
        cause = f"The command {command!r} did not write its generated file again."
        action = "Run the command by hand, correct it, then run the fix-up again."
        try:
            run = FixedCommandFactory(shlex.split(command), folder).create()
            await run.execute()
        except (SEFixedCommandError, ValueError) as error:
            self.logger.error("A generation command cannot run (%s).", type(error).__name__)
            raise SETicketFixupConflict(cause, action) from error
        if run.result is None or run.result.status is not FixedCommandStatus.DONE:
            self.logger.error("A generation command of %s failed.", self.ticket_id)
            raise SETicketFixupConflict(cause, action)
        self.logger.debug("Ran a generation command of %s.", self.ticket_id)

    async def _advance(self, commit: str, tip: str, own: bool) -> None:
        """Move the ticket's branch forward to a commit made in the temporary worktree.

        Args:
            commit (str): The new commit, a descendant of the tip.
            tip (str): The commit the branch must still be at.
            own (bool): Whether the branch is checked out in the ticket's own worktree.

        Raises:
            SEGitError: If Git fails, or the own worktree holds changes the new commit would overwrite.
        """
        if own:
            await self.git.call(["merge", "--ff-only", "-q", commit], self.checkout, self.ENVIRONMENT)
        else:
            await self.git.call(["update-ref", f"refs/heads/{self.branch}", commit, tip], self.root)
        self.logger.debug("Moved %s to %s.", self.branch, commit)

    ############################
    # Publicly Exposed Methods #
    ############################

    def message(self, subject: str) -> str:
        """Write the message of the fix-up commit.

        Args:
            subject (str): What the fix-up fixes.

        Returns:
            str: The ticket and the stripped subject.
        """
        return self.MESSAGE.format(ticket=self.ticket_id, subject=subject.strip())

    def folder(self) -> Path:
        """Return the temporary worktree, beside the main checkout.

        Returns:
            Path: The folder.
        """
        return self.root.parent / (self.root.name + self.FOLDER_SUFFIX) / self.ticket_id

    async def changed(self, paths: Sequence[str]) -> List[str]:
        """List the paths whose bytes in the checkout differ from the tip of the branch.

        Args:
            paths (Sequence[str]): The paths, relative to the checkout.

        Returns:
            List[str]: The changed paths in the order given, with forward slashes, one side missing counting too.

        Raises:
            SEGitError: If the branch does not exist or Git fails.
        """
        tip = await self._tip()
        changed: List[str] = []
        for path in (given.replace("\\", "/") for given in paths):
            if self._content(self.checkout / path) != await self._blob(tip, path):
                changed.append(path)
        self.logger.debug("%d paths of %s differ from the branch.", len(changed), self.ticket_id)
        return changed

    async def kept(self, subject: str) -> Optional[str]:
        """Find a fix-up commit of the local branch that was not pushed.

        Args:
            subject (str): What the fix-up fixes.

        Returns:
            Optional[str]: The full sha, or ``None``.

        Raises:
            SEGitError: If Git fails.
        """
        commit = await self._find(subject, f"refs/heads/{self.branch}", [f"refs/remotes/{self.REMOTE}/{self.branch}"])
        self.logger.debug("The kept fix-up of %s is %s.", self.ticket_id, commit)
        return commit

    async def pushed(self, subject: str) -> Optional[str]:
        """Find a fix-up commit that was pushed and is not yet on the development branch.

        Args:
            subject (str): What the fix-up fixes.

        Returns:
            Optional[str]: The full sha, or ``None``.

        Raises:
            SEGitError: If Git fails.
        """
        commit = await self._find(
            subject,
            f"refs/remotes/{self.REMOTE}/{self.branch}",
            [f"refs/remotes/{self.REMOTE}/{self.development_branch}"],
        )
        self.logger.debug("The pushed fix-up of %s is %s.", self.ticket_id, commit)
        return commit

    async def conflicts(self) -> bool:
        """Tell whether the branch does not merge cleanly with the remote development branch.

        Returns:
            bool: ``True`` when it does not.

        Raises:
            SEGitError: If Git cannot run.
        """
        code, _ = await self.git.probe(
            [
                "merge-tree",
                "--write-tree",
                f"refs/heads/{self.branch}",
                f"refs/remotes/{self.REMOTE}/{self.development_branch}",
            ],
            self.root,
        )
        self.logger.debug("The branch %s conflicts: %s.", self.branch, code != 0)
        return code != 0

    async def merge_development(self) -> str:
        """Merge the remote development branch into the ticket's branch with a merge commit.

        Returns:
            str: The full sha of the merge commit, or the tip when the branch already holds the development branch.

        Raises:
            SETicketFixupConflict: If no rule resolves a conflict, the branch being left unchanged.
            SEGitError: If Git fails.
        """
        tip = await self._tip()
        reference = f"refs/remotes/{self.REMOTE}/{self.development_branch}"
        development = (await self.git.call(["rev-parse", "--verify", reference], self.root)).strip()
        code, _ = await self.git.probe(["merge-base", "--is-ancestor", development, tip], self.root)
        if code == 0:
            self.logger.info("The branch %s already holds the development branch.", self.branch)
            return tip
        own = await self._own()
        try:
            folder = await self._add_worktree(tip)
            code, error = await self.git.probe(
                ["merge", "--no-ff", "--no-commit", development], folder, self.ENVIRONMENT
            )
            if code != 0:
                if not await self.git.call(["ls-files", "-u"], folder):
                    self.logger.error("Git cannot merge into %s.", self.branch)
                    raise SEGitError(f"Git cannot merge into {self.branch}: {error.strip()}", GitProcess.ACTION)
                await self._resolve(folder)
            message = self.MERGE_MESSAGE.format(development=self.development_branch, branch=self.branch)
            await self.git.call(["commit", "-q", "-m", message], folder, self.ENVIRONMENT)
            commit = (await self.git.call(["rev-parse", "HEAD"], folder)).strip()
            await self._advance(commit, tip, own)
        finally:
            await self.remove()
        self.logger.info("Merged %s into %s as %s.", self.development_branch, self.branch, commit)
        return commit

    async def commit(self, paths: Sequence[str], subject: str) -> str:
        """Make one commit of exactly the named paths, with the checkout's bytes, on the tip of the branch.

        Args:
            paths (Sequence[str]): The paths, relative to the checkout. A path missing there is removed.
            subject (str): What the fix-up fixes.

        Returns:
            str: The full sha of the commit.

        Raises:
            SEGitError: If Git fails, or no path differs from the branch.
        """
        tip = await self._tip()
        own = await self._own()
        try:
            folder = self.checkout if own else await self._add_worktree(tip)
            staged: List[str] = []
            for path in (given.replace("\\", "/") for given in paths):
                present = self._exists(self.checkout / path)
                if not present and await self._blob(tip, path) is None:
                    self.logger.debug("Nothing to commit for %s.", path)
                    continue
                if not own:
                    self._copy(self.checkout / path, folder / path)
                arguments = ["add"] if present else ["rm", "--cached", "-q", "--ignore-unmatch"]
                await self.git.call([*arguments, "--", path], folder, self.ENVIRONMENT)
                staged.append(path)
            if not staged:
                self.logger.error("No path of %s can be committed.", self.ticket_id)
                raise SEGitError(f"No path of {self.ticket_id} can be committed.", "Name a changed file.")
            await self.git.call(["commit", "-q", "-m", self.message(subject), "--", *staged], folder, self.ENVIRONMENT)
            commit = (await self.git.call(["rev-parse", "HEAD"], folder)).strip()
            if not own:
                await self._advance(commit, tip, own)
        finally:
            await self.remove()
        self.logger.info("Made the fix-up commit %s of %s on %s.", commit, self.ticket_id, self.branch)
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
