from __future__ import annotations

# Standard library imports
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from bootstrap_harness.github.branches.branch_backup import BranchBackup
from bootstrap_harness.github.branches.branch_printer import BranchPrinter
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


class BranchCleaner:
    """The deletion of every merged, integrated or superseded branch and folder, after a backup (TKT-25).

    Attributes:
        git (TicketGit): Runs git.
        backup (BranchBackup): Writes the bundle that every deletion needs first.
        printer (BranchPrinter): Writes what was, or would be, deleted.
        logger (Logger): Logger instance.

    Notes:
        - **A dry run changes nothing**: it lists what it would delete.
        - A branch on GitHub that cannot be deleted there is reported on standard error, and the next prune tries again.
    """

    def __init__(
        self,
        git: Optional[TicketGit] = None,
        backup: Optional[BranchBackup] = None,
        printer: Optional[BranchPrinter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the cleaner.

        Args:
            git (Optional[TicketGit]): Runs git. Defaults to a new one.
            backup (Optional[BranchBackup]): Writes the bundle. Defaults to one on ``git`` and ``printer``.
            printer (Optional[BranchPrinter]): Writes the lines. Defaults to one on the standard streams.
            logger (Optional[Logger]): Logger instance.
        """
        self.git = git if git else TicketGit()
        self.printer = printer if printer else BranchPrinter()
        self.backup = backup if backup else BranchBackup(self.git, self.printer)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def clean(self, main: Path, verdicts: List[BranchVerdict], dry_run: bool) -> List[BranchVerdict]:
        """Delete every merged, integrated or superseded branch and folder, after a backup.

        Args:
            main (Path): The main checkout.
            verdicts (List[BranchVerdict]): The verdict of every branch and folder.
            dry_run (bool): Whether to only list what would be deleted.

        Returns:
            List[BranchVerdict]: What was deleted, or would be.
        """
        doomed = [verdict for verdict in verdicts if verdict.deletable]
        if not doomed:
            self.printer.out("🌿 No branch to delete: every branch left has work of its own or is protected.")
            return []
        if dry_run:
            for verdict in doomed:
                self.printer.out(f"  🧹 would delete {verdict.label} ({verdict.kind})")
            self.printer.out(f"🌿 Dry run: {len(doomed)} to delete, nothing changed.")
            return doomed
        bundle = self.backup.backup(main, doomed)
        self.printer.out(f"💾 Backup: {bundle} ({len(doomed)} branches and folders)")
        for verdict in doomed:
            if verdict.worktree is not None:
                self.git.command(main, "worktree", "remove", "--force", str(verdict.worktree), check=False)
        local = [verdict.name for verdict in doomed if not verdict.remote and verdict.folder is None]
        if local:
            self.git.command(main, "branch", "-D", *local)
        remote = [verdict.name for verdict in doomed if verdict.remote]
        if remote and self.git.has_remote(main):
            code, _ = self.git.command(main, "push", "--quiet", TicketGit.REMOTE, "--delete", *remote, check=False)
            if code != 0:
                self.logger.info("GitHub kept %d branch(es) that were to be deleted.", len(remote))
                self.printer.err(f"note: GitHub kept {', '.join(remote)}: delete them there, or run prune again.")
        for verdict in doomed:
            if verdict.folder is not None:
                shutil.rmtree(verdict.folder)
                if not any(verdict.folder.parent.iterdir()):
                    verdict.folder.parent.rmdir()
        self.git.command(main, "worktree", "prune", check=False)
        for verdict in doomed:
            self.printer.out(f"  🧹 {verdict.label} deleted ({verdict.kind})")
        self.printer.out(f"↩️  Restore any of them with: git fetch {bundle} 'refs/*:refs/restored/*'")
        self.logger.info("Deleted %d branches and folders, backed up in %s.", len(doomed), bundle)
        return doomed
