from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from bootstrap_harness.github.branches.branch_classifier import BranchClassifier
from bootstrap_harness.github.branches.branch_cleaner import BranchCleaner
from bootstrap_harness.github.branches.branch_printer import BranchPrinter
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.tickets.cleanup.task_worktrees import TaskWorktrees
from bootstrap_harness.tickets.group.done_tickets import DoneTickets


class BranchVerdicts:
    """The verdict of every branch against ``origin/develop`` (TKT-25), for ``tickets.py branches`` and ``prune``.

    Attributes:
        done (DoneTickets): The definition of done, with the ledger.
        classifier (BranchClassifier): Gives every branch and leftover ticket folder its verdict.
        printer (BranchPrinter): Prints the verdicts.
        cleaner (BranchCleaner): Deletes the 🧹 branches, their worktrees and the leftover folders, after a backup.
        keeper (TaskWorktrees): Keeps the last worktree of each task not integrated.
        logger (Logger): Logger instance.

    Notes:
        - **The branch verdicts of ``tickets.py`` go through this class only**: it joins the definition of done and
          the open tickets of the ledger to the classes of ``bootstrap_harness.github.branches``.
        - **The last worktree of each task not integrated is kept and listed** (REQ-T06-11): it is never deleted by
          ``prune`` or ``sync`` until its task is integrated. Every other branch is judged as before.
    """

    def __init__(
        self,
        done: Optional[DoneTickets] = None,
        classifier: Optional[BranchClassifier] = None,
        printer: Optional[BranchPrinter] = None,
        cleaner: Optional[BranchCleaner] = None,
        keeper: Optional[TaskWorktrees] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the verdicts.

        Args:
            done (Optional[DoneTickets]): The definition of done. Defaults to a new one.
            classifier (Optional[BranchClassifier]): Gives the verdicts. Defaults to a new one.
            printer (Optional[BranchPrinter]): Prints the verdicts. Defaults to a new one.
            cleaner (Optional[BranchCleaner]): Deletes the 🧹 branches. Defaults to a new one.
            keeper (Optional[TaskWorktrees]): Keeps the last task worktrees. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.done = done if done else DoneTickets()
        self.classifier = classifier if classifier else BranchClassifier()
        self.printer = printer if printer else BranchPrinter()
        self.cleaner = cleaner if cleaner else BranchCleaner()
        self.keeper = keeper if keeper else TaskWorktrees()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def verdicts(self, main: Path, fetch: bool) -> Tuple[str, List[BranchVerdict]]:
        """Return the develop reference and the verdict of every branch and leftover ticket folder (TKT-25).

        Args:
            main (Path): The main checkout.
            fetch (bool): Whether to fetch and prune the remote first.

        Returns:
            Tuple[str, List[BranchVerdict]]: The reference, and the verdicts.
        """
        ledger = self.done.ledger
        if fetch and ledger.git.has_remote(main):
            ledger.git.command(main, "fetch", "--quiet", "--prune", ledger.git.REMOTE, check=False)
        ref = ledger.develop_ref(main)
        done = set(self.done.done_tickets(main))
        open_ids = set(ledger.open_tickets(main))
        verdicts = self.classifier.classify(main, ref, done, open_ids)
        self.logger.debug("Judged %d branches against %s.", len(verdicts), ref)
        return ref, self.keeper.keep(main, verdicts, open_ids)

    def show(self, verdicts: List[BranchVerdict], ref: str) -> None:
        """Print the verdicts, one line per branch.

        Args:
            verdicts (List[BranchVerdict]): The verdicts.
            ref (str): The develop reference.
        """
        self.printer.show(verdicts, ref)

    def clean(self, main: Path, verdicts: List[BranchVerdict], dry_run: bool) -> None:
        """List the kept task worktrees, then delete every 🧹 branch, its worktree and the leftover folders.

        Args:
            main (Path): The main checkout.
            verdicts (List[BranchVerdict]): The verdicts.
            dry_run (bool): Whether only to say what would be deleted.
        """
        for verdict in self.keeper.kept(verdicts):
            self.printer.out(f"📌 {verdict.worktree} kept: {verdict.reason}")
        self.cleaner.clean(main, verdicts, dry_run)
