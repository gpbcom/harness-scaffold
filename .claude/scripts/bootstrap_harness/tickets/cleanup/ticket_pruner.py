from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Iterator, Optional

# First-party imports
from bootstrap_harness.tickets.start.ticket_ledger import TicketLedger
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class TicketPruner:
    """The cleanup of ``tickets.py prune`` before its branches are cleaned (TKT-25).

    Attributes:
        ledger (TicketLedger): Reads where each ticket stands, and runs git.
        logger (Logger): Logger instance.

    Notes:
        It removes the merged legacy worktrees and their empty folder, brings ``develop`` up to date, and puts the main
        checkout back on ``develop`` once no ticket is open and ``feature/tickets`` is merged. Each step yields the
        line it prints when it is done, so that the command prints it at once, before the next step runs.
    """

    def __init__(self, ledger: Optional[TicketLedger] = None, logger: Optional[Logger] = None) -> None:
        """Create the cleanup.

        Args:
            ledger (Optional[TicketLedger]): Reads the tickets. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.ledger = ledger if ledger else TicketLedger()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def prune(self, main: Path) -> Iterator[str]:
        """Remove the merged legacy worktrees, bring develop up to date, and leave feature/tickets once all is merged.

        Args:
            main (Path): The main checkout.

        Yields:
            str: Each line to print, as its step is done.
        """
        git, prefix, shared = self.ledger.git, TicketHomes.BRANCH_PREFIX, TicketHomes.SHARED_BRANCH
        develop, remote = git.DEVELOP, git.REMOTE
        ref = self.ledger.develop_ref(main, fetch=True)
        merged = self.ledger.merged_tickets(main, ref)
        for path, branch in git.worktrees(main):
            ticket = branch[len(prefix) :] if branch.startswith(prefix) else ""
            if not self.ledger.TICKET_ID.match(ticket) or ticket not in merged:
                continue
            if git.command(main, "merge-base", "--is-ancestor", branch, ref, check=False)[0] != 0 or not git.is_clean(
                path
            ):
                yield f"⚠️  {ticket} is merged but {path} has more work: kept."
                continue
            git.command(main, "worktree", "remove", "--force", str(path))
            git.command(main, "branch", "-D", branch, check=False)
            self.logger.info("Removed the worktree and the branch of %s.", ticket)
            yield f"🧹 {ticket}: its own worktree and branch removed"
            if path.parent.is_dir() and not any(path.parent.iterdir()):
                path.parent.rmdir()
                yield f"🧹 {path.parent} removed"
        branch = git.command(main, "branch", "--show-current")[1]
        if ref != develop and branch != develop:
            git.command(main, "fetch", "--quiet", remote, f"{develop}:{develop}", check=False)
        shared_merged = git.command(main, "merge-base", "--is-ancestor", shared, ref, check=False)[0] == 0
        if branch == shared and not self.ledger.states.open_states(main) and shared_merged and git.is_clean(main):
            git.command(main, "checkout", "--quiet", develop)
            git.command(main, "branch", "-D", shared, check=False)
            self.logger.info("The main checkout is back on %s.", develop)
            yield f"🏁 Every ticket is merged: the main checkout is back on {develop}"
            branch = develop
        up_to_date = branch == develop and ref != develop and git.is_clean(main)
        if up_to_date and git.command(main, "merge", "--ff-only", "--quiet", ref, check=False)[0] == 0:
            yield f"⏩ {develop} is up to date with {ref}"
