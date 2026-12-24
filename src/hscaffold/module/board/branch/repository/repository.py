from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set

# First-party imports
from hscaffold.core.file.tree.tree import FileTree
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.module.board.branch.reference.reference import BranchReference
from hscaffold.model.module.board.branch.worktree.worktree import BranchWorktree
from hscaffold.module.board.branch.exception import SEBranchRepositoryMissing


class BranchRepository:
    """Read, compare and delete branches through Git.

    Attributes:
        HEADS (ClassVar[str]): The prefix of the local branch references.
        REMOTES (ClassVar[str]): The prefix of the tracking references.
        PREFERRED_REMOTE (ClassVar[str]): The remote chosen when several are listed.
        ACTION (ClassVar[str]): The action a missing repository suggests.
        root (Path): A folder of the repository, its main checkout or one of its worktrees.
        git (GitProcess): The Git runner.
        tree (FileTree): What removes a worktree's folder left behind.
        logger (Logger): The logger of the repository.

    Notes:
        - Every call goes through ``GitProcess``, each argument one list item, with ``--`` before names where Git
          allows it.
        - **Nothing here judges a branch**: the callers never give a long-lived branch to a deletion.
        - ``fetch`` writes only under ``refs/remotes/<remote>/`` and moves no local branch.
    """

    HEADS: ClassVar[str] = "refs/heads/"
    REMOTES: ClassVar[str] = "refs/remotes/"
    PREFERRED_REMOTE: ClassVar[str] = "origin"
    ACTION: ClassVar[str] = "Run the command inside a Git repository."

    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the repository handle.

        Args:
            root (Path): A folder of the repository.
            git (Optional[GitProcess]): The Git runner, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.git = git if git else GitProcess()
        self.tree = FileTree()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _branch_of(self, record: Dict[str, str]) -> Optional[str]:
        """Return the branch a worktree holds.

        Args:
            record (Dict[str, str]): One worktree record.

        Returns:
            Optional[str]: The branch name, ``None`` when detached or bare.
        """
        reference = record.get("branch", "")
        branch = reference[len(self.HEADS) :] if reference.startswith(self.HEADS) else None
        self.logger.debug("The worktree holds the branch %s.", branch)
        return branch

    async def _references(self, prefix: str) -> Dict[str, str]:
        """Read the references under a prefix.

        Args:
            prefix (str): The prefix, ending with a slash.

        Returns:
            Dict[str, str]: The name after the prefix to the full commit, ``HEAD`` left out.
        """
        text = await self.git.call(
            ["for-each-ref", "--format=%(refname)\t%(objectname)", "--", prefix.rstrip("/")], self.root
        )
        found: Dict[str, str] = {}
        for line in text.splitlines():
            name, _, commit = line.partition("\t")
            short = name[len(prefix) :]
            if name.startswith(prefix) and short != "HEAD" and commit:
                found[short] = commit
        self.logger.debug("Found %d references under %s.", len(found), prefix)
        return found

    async def _records(self) -> List[Dict[str, str]]:
        """Read the worktrees Git registers, the main checkout first.

        Returns:
            List[Dict[str, str]]: One dictionary per worktree, its keys the porcelain labels.
        """
        text = await self.git.call(["worktree", "list", "--porcelain", "-z"], self.root)
        records: List[Dict[str, str]] = []
        current: Dict[str, str] = {}
        for field in text.split("\0"):
            if not field:
                if current:
                    records.append(current)
                current = {}
                continue
            label, _, value = field.partition(" ")
            current[label] = value
        if current:
            records.append(current)
        self.logger.debug("Git registers %d worktrees.", len(records))
        return records

    ############################
    # Publicly Exposed Methods #
    ############################

    async def check(self) -> None:
        """Check that the root is in a Git repository.

        Raises:
            SEBranchRepositoryMissing: If it is in no repository.
        """
        code, _ = await self.git.probe(["rev-parse", "--git-dir"], self.root)
        if code != 0:
            self.logger.error("The folder %s is in no Git repository.", self.root)
            raise SEBranchRepositoryMissing(f"The folder {self.root} is in no Git repository.", self.ACTION)
        self.logger.debug("The folder %s is in a Git repository.", self.root)

    async def remote(self) -> Optional[str]:
        """Choose the remote to read.

        Returns:
            Optional[str]: ``origin`` when listed, else the first name sorted, else ``None``.
        """
        names = sorted(
            line.strip() for line in (await self.git.call(["remote"], self.root)).splitlines() if line.strip()
        )
        chosen = self.PREFERRED_REMOTE if self.PREFERRED_REMOTE in names else (names[0] if names else None)
        self.logger.debug("The remote is %s.", chosen)
        return chosen

    async def fetch(self, remote: str) -> bool:
        """Fetch every branch of a remote into its tracking references only.

        Args:
            remote (str): The remote name.

        Returns:
            bool: ``True`` when Git fetched, ``False`` when it refused or timed out.
        """
        refspec = f"+{self.HEADS}*:{self.REMOTES}{remote}/*"
        try:
            code, message = await self.git.probe(["fetch", "--quiet", "--no-tags", remote, refspec], self.root)
        except SEGitError as error:
            self.logger.warning("Cannot fetch %s (%s).", remote, type(error).__name__)
            return False
        if code != 0:
            self.logger.warning("Git refused to fetch %s with exit code %d.", remote, code)
            self.logger.debug("Git said: %s", message.strip())
            return False
        self.logger.info("Fetched %s.", remote)
        return True

    async def shallow(self) -> bool:
        """Tell whether the repository is a shallow clone.

        Returns:
            bool: ``True`` when it is shallow.
        """
        return (await self.git.call(["rev-parse", "--is-shallow-repository"], self.root)).strip() == "true"

    async def heads(self) -> List[BranchReference]:
        """Read the local branches.

        Returns:
            List[BranchReference]: Each local branch with its full commit, in ``for-each-ref`` order.
        """
        found = await self._references(self.HEADS)
        self.logger.debug("Read %d local branches.", len(found))
        return [BranchReference(name=name, commit=commit) for name, commit in found.items()]

    async def tracked(self, remote: str) -> List[BranchReference]:
        """Read the tracking references of a remote.

        Args:
            remote (str): The remote name.

        Returns:
            List[BranchReference]: Each branch with its full commit, in ``for-each-ref`` order, ``HEAD`` left out.
        """
        found = await self._references(f"{self.REMOTES}{remote}/")
        self.logger.debug("Read %d tracking references of %s.", len(found), remote)
        return [BranchReference(name=name, commit=commit) for name, commit in found.items()]

    async def resolves(self, reference: str) -> bool:
        """Tell whether a reference or hash names a commit that is here.

        Args:
            reference (str): The reference or hash.

        Returns:
            bool: ``True`` when it names a commit.
        """
        code, _ = await self.git.probe(["rev-parse", "--verify", "--quiet", f"{reference}^{{commit}}"], self.root)
        self.logger.debug("%s resolves with exit code %d.", reference, code)
        return code == 0

    async def compared(self, base: str, reference: str) -> bool:
        """Tell whether both names are here and share a common history.

        Args:
            base (str): The base name.
            reference (str): The name compared with it.

        Returns:
            bool: ``True`` when a merge base exists.
        """
        if not (await self.resolves(base) and await self.resolves(reference)):
            self.logger.debug("%s and %s do not both resolve.", base, reference)
            return False
        code, _ = await self.git.probe(["merge-base", base, reference], self.root)
        return code == 0

    async def ancestor(self, reference: str, base: str) -> bool:
        """Tell whether a reference is reachable from a base.

        Args:
            reference (str): The reference.
            base (str): The base.

        Returns:
            bool: ``True`` when the reference is an ancestor of the base.
        """
        code, _ = await self.git.probe(["merge-base", "--is-ancestor", reference, base], self.root)
        self.logger.debug("%s against %s gives exit code %d.", reference, base, code)
        return code == 0

    async def own_subjects(self, base: str, reference: str) -> List[str]:
        """Read the subjects of the commits a branch holds that its base does not.

        Args:
            base (str): The base.
            reference (str): The branch.

        Returns:
            List[str]: The subjects of the commits ``git cherry`` marks with ``+``, then those of the merge commits.

        Notes:
            - ``git cherry`` leaves merge commits out, so their subjects are read apart.
        """
        cherry = await self.git.call(["cherry", "-v", base, reference], self.root)
        subjects: List[str] = []
        for line in cherry.splitlines():
            if line.startswith("+ "):
                subjects.append(line[2:].partition(" ")[2])
        merges = await self.git.call(["log", "--merges", "--format=%s", f"{base}..{reference}", "--"], self.root)
        subjects.extend(line for line in merges.splitlines() if line)
        self.logger.debug("%s holds %d own commits over %s.", reference, len(subjects), base)
        return subjects

    async def subjects(self, reference: str) -> List[str]:
        """Read every commit subject reachable from a reference.

        Args:
            reference (str): The reference.

        Returns:
            List[str]: The subjects, newest first.
        """
        text = await self.git.call(["log", "--format=%s", reference, "--"], self.root)
        found = [line for line in text.splitlines() if line]
        self.logger.debug("%s reaches %d commits.", reference, len(found))
        return found

    async def in_use(self) -> Set[str]:
        """Read the branches that are checked out or locked.

        Returns:
            Set[str]: The branches of the main checkout, of the worktree that holds the root and of locked worktrees.
        """
        records = await self._records()
        top = (await self.git.call(["rev-parse", "--show-toplevel"], self.root)).strip()
        here = Path(top).resolve()
        used: Set[str] = set()
        for index, record in enumerate(records):
            branch = self._branch_of(record)
            path = Path(record.get("worktree", "")).resolve()
            if branch and (index == 0 or path == here or "locked" in record):
                used.add(branch)
        self.logger.debug("%d branches are in use.", len(used))
        return used

    async def worktrees(self) -> List[BranchWorktree]:
        """Read the linked worktrees whose branch is not in use.

        Returns:
            List[BranchWorktree]: Each free branch with the resolved path of its worktree, in Git's order.
        """
        used = await self.in_use()
        found: List[BranchWorktree] = []
        for record in (await self._records())[1:]:
            branch = self._branch_of(record)
            if branch and branch not in used:
                found.append(BranchWorktree(branch=branch, path=Path(record["worktree"]).resolve()))
        self.logger.debug("%d linked worktrees are free.", len(found))
        return found

    async def common_folder(self) -> Path:
        """Read the common Git folder.

        Returns:
            Path: The resolved common Git folder.
        """
        text = await self.git.call(["rev-parse", "--git-common-dir"], self.root)
        folder = (self.root / text.strip()).resolve()
        self.logger.debug("The common Git folder is %s.", folder)
        return folder

    async def delete_local(self, name: str) -> None:
        """Delete a local branch.

        Args:
            name (str): The branch name.

        Raises:
            SEGitError: If Git refuses.
        """
        await self.git.call(["branch", "-D", "--", name], self.root)
        self.logger.info("Deleted the local branch %s.", name)

    async def delete_tracked(self, remote: str, name: str) -> None:
        """Delete a tracking reference, doing nothing when it is already gone.

        Args:
            remote (str): The remote name.
            name (str): The branch name.

        Raises:
            SEGitError: If Git refuses.
        """
        reference = f"{self.REMOTES}{remote}/{name}"
        code, _ = await self.git.probe(["show-ref", "--verify", "--quiet", reference], self.root)
        if code != 0:
            self.logger.debug("The reference %s is already gone.", reference)
            return
        await self.git.call(["update-ref", "-d", reference], self.root)
        self.logger.info("Deleted the reference %s.", reference)

    async def remove_worktree(self, path: Path) -> None:
        """Remove a worktree with its uncommitted files.

        Args:
            path (Path): The worktree folder.

        Raises:
            SEGitError: If Git refuses to prune.
            OSError: If the folder stays.
        """
        await self.git.probe(["worktree", "remove", "--force", str(path)], self.root)
        if path.exists():
            self.tree.remove(path)
        await self.git.call(["worktree", "prune"], self.root)
        self.logger.info("Removed the worktree %s.", path)
