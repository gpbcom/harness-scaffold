from __future__ import annotations

# Standard library imports
import os
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from bootstrap_harness.github.branches.branch_backup import BranchBackup
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


class BranchRebaser:
    """The rebase of one 🌱 live local branch onto ``develop``, where it is checked out or in a temporary worktree.

    Attributes:
        SYNC_FOLDER_SUFFIX (str): The end of the name of the folder, beside the main checkout, of the temporary trees.
        TREE_PREFIX (str): The start of the name of a temporary tree, followed by the id of the process that made it.
        git (TicketGit): Runs git.
        backup (BranchBackup): Tells whether a worktree holds uncommitted work, with the Git LFS filter off.
        logger (Logger): Logger instance.

    Notes:
        - **A branch is never rebased under someone's work**: a branch checked out in the main checkout, or in a
          worktree with uncommitted changes, is left as it is, with a note.
        - **A conflict changes nothing**: ``git merge-tree`` tells it first, without a worktree, so that a branch
          that conflicts costs no checkout at every sync; a rebase that conflicts all the same is aborted
          (``git rebase --abort``). The branch stays where it was, and the person rebases it by hand.
        - A branch checked out nowhere is rebased in a temporary worktree, in a folder beside the main checkout
          (``.<repository>-erp-sync``), never in ``/tmp`` or ``.git`` (TKT-27), checked out with the Git LFS filter
          off; the tree is removed whatever happens, and the next sync removes what a killed one left.
        - It never pushes: the GitHub side rebases the branches of the open pull requests.
    """

    SYNC_FOLDER_SUFFIX: ClassVar[str] = "-erp-sync"
    TREE_PREFIX: ClassVar[str] = "erp-sync-"

    def __init__(
        self, git: Optional[TicketGit] = None, backup: Optional[BranchBackup] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the rebaser.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            backup (Optional[BranchBackup]): Tells whether a worktree is clean. Defaults to one on ``git``.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.backup = backup if backup else BranchBackup(self.git)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _rebase_in(self, tree: Path, ref: str, options: Tuple[str, ...]) -> bool:
        """Rebase the branch checked out in a tree onto ``ref``, and abort the rebase when it conflicts.

        Args:
            tree (Path): The worktree.
            ref (str): The reference of ``develop``.
            options (Tuple[str, ...]): The ``git -c`` options of every command run in the tree.

        Returns:
            bool: ``True`` when the branch was rebased, ``False`` when the rebase was aborted.
        """
        if self.git.command(tree, *options, "rebase", "--quiet", ref, check=False)[0] == 0:
            return True
        self.git.command(tree, *options, "rebase", "--abort", check=False)
        self.logger.warning("The rebase of the branch of %s onto %s conflicts: aborted.", tree, ref)
        return False

    def _conflicts(self, main: Path, ref: str, branch: str) -> bool:
        """Tell whether ``branch`` and ``ref`` change the same lines, without a worktree (``git merge-tree``).

        Args:
            main (Path): The main checkout.
            ref (str): The reference of ``develop``.
            branch (str): The branch.

        Returns:
            bool: ``True`` when their merge conflicts; ``False`` when it does not, or git cannot tell.
        """
        self.logger.debug("Checking whether %s conflicts with %s.", branch, ref)
        code, _ = self.git.command(main, "merge-tree", "--write-tree", "--quiet", ref, branch, check=False)
        return code == 1

    def _remove_tree(self, main: Path, tree: Path) -> None:
        """Remove a temporary tree, and its folder once empty.

        Args:
            main (Path): The main checkout.
            tree (Path): The temporary tree.
        """
        self.git.command(main, "worktree", "remove", "--force", str(tree), check=False)
        if tree.exists():
            shutil.rmtree(tree, ignore_errors=True)
        self.git.command(main, "worktree", "prune", check=False)
        if tree.parent.is_dir() and not any(tree.parent.iterdir()):
            tree.parent.rmdir()
        self.logger.debug("Removed the temporary tree %s.", tree)

    def _rebase_elsewhere(self, main: Path, branch: str, ref: str) -> Optional[bool]:
        """Rebase a branch checked out nowhere, in a temporary tree removed whatever happens.

        Args:
            main (Path): The main checkout.
            branch (str): The branch.
            ref (str): The reference of ``develop``.

        Returns:
            Optional[bool]: ``True`` when rebased, ``False`` on a conflict, None when it could not be checked out.
        """
        tree = self.trees_folder(main) / f"{self.TREE_PREFIX}{os.getpid()}"
        tree.parent.mkdir(parents=True, exist_ok=True)
        try:
            code, _ = self.git.command(
                main, *BranchBackup.NO_LFS, "worktree", "add", "--quiet", str(tree), branch, check=False
            )
            if code != 0:
                self.logger.warning("The branch %s could not be checked out in %s.", branch, tree)
                return None
            return self._rebase_in(tree, ref, BranchBackup.NO_LFS)
        finally:
            self._remove_tree(main, tree)

    ############################
    # Publicly Exposed Methods #
    ############################

    def trees_folder(self, main: Path) -> Path:
        """Return the folder of the temporary trees, beside the main checkout.

        Args:
            main (Path): The main checkout.

        Returns:
            Path: ``.<repository>-erp-sync`` beside the main checkout.
        """
        return main.parent / f".{main.name}{self.SYNC_FOLDER_SUFFIX}"

    def sweep(self, main: Path) -> None:
        """Remove the temporary trees a killed sync left, under the sync lock, so that none of them is in use.

        Args:
            main (Path): The main checkout.
        """
        folder = self.trees_folder(main)
        for tree in sorted(folder.glob(f"{self.TREE_PREFIX}*")) if folder.is_dir() else []:
            self.logger.warning("Removing the temporary tree %s that a stopped sync left.", tree)
            self._remove_tree(main, tree)

    def rebase(self, main: Path, verdict: BranchVerdict, ref: str, current: str, dry_run: bool) -> Optional[str]:
        """Rebase one 🌱 live local branch onto ``ref``, or say why it is left.

        Args:
            main (Path): The main checkout.
            verdict (BranchVerdict): The verdict of the branch, with the worktree that has it checked out.
            ref (str): The reference of ``develop``.
            current (str): The branch checked out in the main checkout.
            dry_run (bool): Whether only to say what would be done.

        Returns:
            Optional[str]: The line to print, or None when the branch already holds ``ref``.
        """
        branch, tree = verdict.name, verdict.worktree
        if self.git.command(main, "merge-base", "--is-ancestor", ref, branch, check=False)[0] == 0:
            self.logger.debug("%s already holds %s.", branch, ref)
            return None
        if branch == current:
            return f"  ⏸️  {branch} left: checked out in the main checkout, rebase it by hand"
        if tree is not None and not tree.is_dir():
            return f"  ⏸️  {branch} left: its worktree {tree} is missing"
        if tree is not None and self.backup.has_uncommitted_work(tree):
            return f"  ⏸️  {branch} left: its worktree {tree} has uncommitted changes"
        before = self.git.command(main, "rev-parse", branch)[1]
        conflict = f"  ⚠️  {branch} left at {before[:12]}: its rebase onto {ref} conflicts, rebase it by hand"
        if self._conflicts(main, ref, branch):
            self.logger.warning("%s conflicts with %s: left as it is.", branch, ref)
            return conflict
        where = f" in {tree}" if tree is not None else ""
        if dry_run:
            return f"  🌱 would rebase {branch} onto {ref}{where}"
        rebased = self._rebase_in(tree, ref, ()) if tree is not None else self._rebase_elsewhere(main, branch, ref)
        if rebased is None:
            return f"  ⏸️  {branch} left: it could not be checked out in a temporary worktree"
        if not rebased:
            return conflict
        self.logger.info("Rebased %s onto %s.", branch, ref)
        return f"  🌱 {branch} rebased onto {ref}{where}"
