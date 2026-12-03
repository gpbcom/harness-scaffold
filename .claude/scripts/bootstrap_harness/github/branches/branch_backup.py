from __future__ import annotations

# Standard library imports
import tempfile
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.github.branches.branch_classifier import BranchClassifier
from bootstrap_harness.github.branches.branch_printer import BranchPrinter
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class BranchBackup:
    """The bundle written before a branch, a worktree or a leftover folder is deleted (TKT-25).

    Attributes:
        BACKUPS (str): The folder of the bundles, in the state folder of the common git directory.
        BACKUP_REFS (str): The temporary references that hold the uncommitted work while the bundle is written.
        NO_LFS (Tuple[str, ...]): The ``git -c`` options that turn the Git LFS filter off.
        git (TicketGit): Runs git.
        printer (BranchPrinter): Writes the error of a failed backup.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is deleted when the bundle cannot be written**: the error is written on standard error and raised.
        - The backup reads a worktree's files as they are on disk, so the Git LFS filter stays off: with it, git hashed
          every LFS pointer of the checkout through ``git-lfs`` (17 s a worktree for SimpleERP's 90 000 files, 1.6 s
          without), and the prune of 60 workers was killed before it deleted anything. A worker holds the pointers,
          which the backup keeps.
    """

    BACKUPS: ClassVar[str] = "backups"
    BACKUP_REFS: ClassVar[str] = "refs/erp-backup"
    NO_LFS: ClassVar[Tuple[str, ...]] = (
        "-c",
        "filter.lfs.process=",
        "-c",
        "filter.lfs.clean=",
        "-c",
        "filter.lfs.smudge=",
        "-c",
        "filter.lfs.required=false",
    )

    def __init__(
        self, git: Optional[TicketGit] = None, printer: Optional[BranchPrinter] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the backup.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            printer (Optional[BranchPrinter]): Writes the error. Defaults to one on the standard streams.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.printer = printer if printer else BranchPrinter()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _snapshot_commit(self, main: Path, folder: Path, parent: Optional[str], message: str) -> str:
        """Return a commit of every file of ``folder`` (ignored files excepted), on a temporary index.

        Args:
            main (Path): The main checkout.
            folder (Path): The worktree or folder to save.
            parent (Optional[str]): The commit it starts from, or ``None`` for a folder.
            message (str): The message of the commit.

        Returns:
            str: The commit. Nothing is staged.
        """
        with tempfile.TemporaryDirectory() as scratch:
            index = Path(scratch) / "index"
            tree_git = [*self.NO_LFS, "--git-dir", str(self.git.common_dir(main)), "--work-tree", str(folder)]
            if parent:
                self.git.command(main, *tree_git, "read-tree", parent, index=index)
            self.git.command(main, *tree_git, "add", "-A", ".", index=index)
            tree = self.git.command(main, *tree_git, "write-tree", index=index)[1]
        parents = ["-p", parent] if parent else []
        commit = self.git.command(main, "commit-tree", tree, *parents, "-m", message)[1]
        self.logger.debug("Saved %s as %s.", folder, commit)
        return commit

    ############################
    # Publicly Exposed Methods #
    ############################

    def has_uncommitted_work(self, folder: Path) -> bool:
        """Return whether a worktree or folder holds uncommitted work, read with the Git LFS filter off.

        Args:
            folder (Path): The worktree or folder.

        Returns:
            bool: ``True`` when ``git status --porcelain`` lists a file.
        """
        return bool(self.git.command(folder, *self.NO_LFS, "status", "--porcelain", check=False)[1])

    def backup(self, main: Path, doomed: List[BranchVerdict]) -> Path:
        """Write one bundle with every branch about to be deleted and the uncommitted work about to be removed.

        Args:
            main (Path): The main checkout.
            doomed (List[BranchVerdict]): The branches and folders about to be deleted.

        Returns:
            Path: The bundle.

        Raises:
            Exception: Whatever stopped git from writing the bundle, after its type is written on standard error.
        """
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        folder = self.git.common_dir(main) / TicketStates.STATE_FOLDER / self.BACKUPS
        folder.mkdir(parents=True, exist_ok=True)
        bundle = folder / f"branches-{stamp}.bundle"
        refs: List[str] = []
        saved: List[str] = []
        for number, verdict in enumerate(doomed):
            if verdict.folder is not None:
                commit = self._snapshot_commit(main, verdict.folder, None, f"Leftover folder {verdict.folder}")
                saved.append(f"{self.BACKUP_REFS}/{stamp}/{number}-{verdict.name}")
                self.git.command(main, "update-ref", saved[-1], commit)
                continue
            refs.append(
                f"{BranchClassifier.REMOTE_PREFIX}{verdict.name}" if verdict.remote else f"refs/heads/{verdict.name}"
            )
            if (
                verdict.worktree is not None
                and verdict.worktree.is_dir()
                and self.has_uncommitted_work(verdict.worktree)
            ):
                parent = self.git.command(verdict.worktree, "rev-parse", "HEAD")[1]
                message = f"Uncommitted work of {verdict.worktree}"
                commit = self._snapshot_commit(main, verdict.worktree, parent, message)
                saved.append(f"{self.BACKUP_REFS}/{stamp}/{number}-{verdict.name}")
                self.git.command(main, "update-ref", saved[-1], commit)
        try:
            self.git.command(main, "bundle", "create", "--quiet", str(bundle), *refs, *saved)
        except Exception as error:
            self.logger.error("The backup bundle %s could not be written: %s.", bundle, type(error).__name__)
            self.printer.err(
                f"error: the backup bundle could not be written ({type(error).__name__}): nothing deleted."
            )
            raise
        finally:
            for ref in saved:
                self.git.command(main, "update-ref", "-d", ref, check=False)
        self.logger.info("Wrote the backup bundle %s of %d refs.", bundle, len(refs) + len(saved))
        return bundle
