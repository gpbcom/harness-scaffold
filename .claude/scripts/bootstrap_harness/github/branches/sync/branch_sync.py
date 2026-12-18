from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.models.exceptions import SESlotWaitError
from bootstrap_harness.github.branches.branch_judge import BranchJudge
from bootstrap_harness.github.branches.branch_printer import BranchPrinter
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict
from bootstrap_harness.github.branches.sync.branch_rebaser import BranchRebaser
from bootstrap_harness.github.branches.sync.checkout_follower import CheckoutFollower
from bootstrap_harness.github.branches.sync.sync_lock import SyncLock
from bootstrap_harness.tickets.cleanup.branch_verdicts import BranchVerdicts
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class BranchSync:
    """``tickets.py sync``: fetch, delete the 🧹 branches, rebase the 🌱 ones, fast-forward the main checkout (TKT-25).

    Attributes:
        UNTOUCHED (Tuple[str, ...]): The branches the sync never deletes nor rebases.
        HOLDER (str): What the sync writes in its lock.
        verdicts (BranchVerdicts): The verdicts of the branches, and their deletion after a backup.
        rebaser (BranchRebaser): Rebases one branch.
        follower (CheckoutFollower): Fast-forwards ``feature/tickets`` in the main checkout.
        lock (SyncLock): One sync at a time on the machine.
        printer (BranchPrinter): Writes the lines and the notes.
        logger (Logger): Logger instance.

    Notes:
        - It runs in the main checkout only, under ``<git common dir>/erp/locks/sync.lock``: a second sync ends at
          once with a note.
        - ``git fetch --prune origin`` first: without a remote, or offline, it notes it and goes on with the refs it
          has.
        - Then it does what ``prune`` does to the branches: every 🧹 local branch, its worktree and the leftover
          ticket folders are deleted after one backup bundle. It deletes nothing on GitHub, which deletes a merged
          branch itself, and it leaves ``develop`` and the main checkout where they are, unlike ``prune``.
        - Then every 🌱 live local branch is rebased onto ``origin/develop`` (``BranchRebaser``), never a 🧹 one.
        - Then the main checkout's ``feature/tickets`` is fast-forwarded to ``origin/develop`` when it has no commit
          of its own and no uncommitted or untracked file of it changed upstream, every such file kept
          (``CheckoutFollower``): the gates of the ticket workflows run from the main checkout, so a harness fix
          merged on ``develop`` takes effect only once it moved.
        - **It never pushes, never rebases** ``feature/tickets``, and never touches ``develop``, ``master`` or
          ``main``.
        - Running it again changes nothing (TKT-23): a branch that holds ``origin/develop`` is skipped. ``--dry-run``
          only says what it would do.
    """

    UNTOUCHED: ClassVar[Tuple[str, ...]] = (*BranchJudge.PROTECTED, TicketHomes.SHARED_BRANCH)
    HOLDER: ClassVar[str] = "tickets.py sync"

    def __init__(
        self,
        verdicts: Optional[BranchVerdicts] = None,
        rebaser: Optional[BranchRebaser] = None,
        follower: Optional[CheckoutFollower] = None,
        lock: Optional[SyncLock] = None,
        printer: Optional[BranchPrinter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the sync.

        Args:
            verdicts (Optional[BranchVerdicts]): The verdicts of the branches. Defaults to a new one.
            rebaser (Optional[BranchRebaser]): Rebases one branch. Defaults to a new one.
            follower (Optional[CheckoutFollower]): Fast-forwards the main checkout. Defaults to a new one.
            lock (Optional[SyncLock]): One sync at a time. Defaults to the lock of the repository.
            printer (Optional[BranchPrinter]): Writes the lines. Defaults to one on the standard streams.
            logger (Optional[Logger]): Logger instance.
        """
        self.verdicts = verdicts if verdicts else BranchVerdicts()
        self.rebaser = rebaser if rebaser else BranchRebaser()
        self.follower = follower if follower else CheckoutFollower()
        self.lock = lock if lock else SyncLock()
        self.printer = printer if printer else BranchPrinter()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git(self) -> TicketGit:
        """Return the git of the ledger, which every verdict reads with.

        Returns:
            TicketGit: Runs git.
        """
        return self.verdicts.done.ledger.git

    def _fetch(self, main: Path) -> None:
        """Fetch ``origin`` and prune the branches it deleted, or note why the local refs are used.

        Args:
            main (Path): The main checkout.
        """
        git = self._git()
        if not git.has_remote(main):
            self.logger.info("No remote %s: the sync uses the local refs.", git.REMOTE)
            self.printer.err(f"note: no remote {git.REMOTE}: synced against the local refs.")
            return
        code, _ = git.command(main, "fetch", "--quiet", "--prune", git.REMOTE, check=False)
        if code != 0:
            self.logger.warning("git fetch %s exited with %d: the sync uses the refs fetched before.", git.REMOTE, code)
            self.printer.err(f"note: git fetch {git.REMOTE} failed (offline?): synced against the refs fetched before.")

    def _work(self, main: Path, dry_run: bool) -> None:
        """Delete the 🧹 local branches, rebase the 🌱 live ones, then fast-forward the main checkout, under the lock.

        Args:
            main (Path): The main checkout.
            dry_run (bool): Whether only to say what would be done.
        """
        if not dry_run:
            self.rebaser.sweep(main)
        self._fetch(main)
        ref, found = self.verdicts.verdicts(main, fetch=False)
        self.printer.out(f"🔁 Sync of the local branches against {ref}{' (dry run)' if dry_run else ''}")
        local: List[BranchVerdict] = [
            verdict for verdict in found if not verdict.remote and verdict.name not in self.UNTOUCHED
        ]
        self.verdicts.clean(main, local, dry_run)
        current = self._git().current_branch(main)
        for verdict in local:
            if not verdict.rebasable:
                continue
            line = self.rebaser.rebase(main, verdict, ref, current, dry_run)
            if line is not None:
                self.printer.out(line)
        for line in self.follower.follow(main, ref, dry_run):
            self.printer.out(line)
        self.printer.out(f"🌿 Sync done against {ref}{': nothing changed' if dry_run else ''}.")
        self.logger.info("Synced the local branches against %s.", ref)

    ############################
    # Publicly Exposed Methods #
    ############################

    def sync(self, top: Path, dry_run: bool) -> int:
        """Sync the local branches with ``origin/develop``, from the main checkout only, one sync at a time.

        Args:
            top (Path): The checkout the command runs in.
            dry_run (bool): Whether only to say what would be done.

        Returns:
            int: 0, or 1 when it runs in a linked worktree.
        """
        git = self._git()
        if git.is_linked_worktree(top):
            self.logger.info("Refused the sync in the linked worktree %s.", top)
            self.printer.err(f"error: run tickets.py sync from the main checkout {git.main_checkout(top)}, not {top}.")
            return 1
        try:
            with self.lock.held(top, self.HOLDER, wait_limit_s=0.0):
                self._work(top, dry_run)
        except SESlotWaitError:
            self.logger.info("Another sync holds the lock: this one does nothing.")
            self.printer.err("note: another tickets.py sync runs: this one does nothing.")
        return 0
