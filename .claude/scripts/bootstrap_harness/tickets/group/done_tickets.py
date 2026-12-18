from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, Optional, Set

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.start.ticket_ledger import TicketLedger
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class DoneTickets:
    """The tickets that need no more work, with why, by THE definition of done of the harness (TKT-23).

    Attributes:
        ledger (TicketLedger): Reads the tickets merged and committed, and the definition of done.
        logger (Logger): Logger instance.

    Notes:
        A ticket is done when it is merged on ``origin/develop`` (its ``EXPLAIN.md`` is there, TKT-14) or when its issue
        is closed on GitHub (done another way, or not planned). Every command that acts on tickets skips these. The
        definition itself is ``DoneDefinition``, below the ledger and the states, which leave the done tickets out of
        the open ones with it (L-106).
    """

    def __init__(self, ledger: Optional[TicketLedger] = None, logger: Optional[Logger] = None) -> None:
        """Create the definition of done.

        Args:
            ledger (Optional[TicketLedger]): Reads the tickets merged and committed. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.ledger = ledger if ledger else TicketLedger()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def github_state(self, main: Path) -> JsonTypes.Object:
        """Return the issues and links recorded in ``.claude/github.json``, or none when the file does not exist.

        Args:
            main (Path): The main checkout.

        Returns:
            JsonTypes.Object: The recorded state.
        """
        return self.ledger.states.done.github_state(main)

    def closed_issues(self, main: Path, state: JsonTypes.Object) -> Set[int]:
        """Return the numbers of the closed issues of the repository: a ticket closed on GitHub is done (TKT-20).

        Args:
            main (Path): The main checkout.
            state (JsonTypes.Object): The state of ``.claude/github.json``.

        Returns:
            Set[int]: The issue numbers, none without GitHub (TKT-24).
        """
        return self.ledger.states.done.closed_issues(main, state)

    def done_tickets(self, main: Path, fetch: bool = False) -> Dict[str, str]:
        """Return every ticket that needs no more work, with why.

        Args:
            main (Path): The main checkout.
            fetch (bool): Whether to fetch ``develop`` first.

        Returns:
            Dict[str, str]: Why each done ticket is done, by ID.
        """
        return self.ledger.states.done.done_tickets(main, fetch)

    def finished_reason(self, main: Path, ticket: str) -> str:
        """Return why a ticket needs no more work (done, or finished with its pull request open).

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket ID.

        Returns:
            str: The reason, or an empty string when the ticket still has work.
        """
        self.logger.debug("Finished reason: main %s, ticket %s.", main, ticket)
        done = self.done_tickets(main, fetch=True)
        if ticket in done:
            return f"{ticket} is already done ({done[ticket]}): there is nothing to plan or run."
        if ticket in self.ledger.finished_tickets(main, self.ledger.develop_ref(main)):
            return (
                f"{ticket} is already finished: its commit waits in the pull request of {TicketHomes.SHARED_BRANCH}. "
                f"Fix a red check with ticket_tree.py fixup --ticket {ticket} (L-70)."
            )
        return ""
