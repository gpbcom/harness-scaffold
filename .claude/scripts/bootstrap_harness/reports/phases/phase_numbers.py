from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, Iterable, List, Optional, Set


class PhaseNumbers:
    """The phases of the roadmap, read from the tickets' IDs: which ticket is in which phase, and which phase is done.

    Attributes:
        TICKET_PHASE (re.Pattern[str]): A ticket ID, whose first number is its phase.
        logger (Logger): Logger instance.

    Notes:
        A phase (a milestone of the board: ``P0``, ``P1``...) is **done** when every ticket of the ticket graph in that
        phase is done, as ``done_tickets()`` of ``tickets.py`` defines it (TKT-23): the caller passes that set.
    """

    TICKET_PHASE: ClassVar[re.Pattern[str]] = re.compile(r"^T(\d+)\.\d{2}$")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def phase_of(self, ticket: str) -> Optional[int]:
        """Return the phase number of a ticket ID (``T0.10`` is in phase 0), or None for another name.

        Args:
            ticket (str): A ticket ID.

        Returns:
            Optional[int]: The phase number.
        """
        self.logger.debug(
            "Returning the phase number of a ticket ID (``T0.10`` is in phase 0), or None for another name."
        )
        match = self.TICKET_PHASE.match(ticket)
        return int(match.group(1)) if match else None

    def phases_of(self, tickets: Iterable[str]) -> Dict[int, List[str]]:
        """Return the tickets of each phase, in ID order.

        Args:
            tickets (Iterable[str]): Ticket IDs.

        Returns:
            Dict[int, List[str]]: The tickets of each phase.
        """
        self.logger.debug("Returning the tickets of each phase, in ID order.")
        found: Dict[int, List[str]] = {}
        for ticket in sorted(tickets, key=lambda t: tuple(int(n) for n in t[1:].split("."))):
            number = self.phase_of(ticket)
            if number is not None:
                found.setdefault(number, []).append(ticket)
        return found

    def done_phases(self, tickets: Iterable[str], done: Set[str]) -> List[int]:
        """Return the phases whose every ticket is done, in order. A phase with no ticket is never done.

        Args:
            tickets (Iterable[str]): Every ticket of the graph.
            done (Set[str]): The tickets that are done.

        Returns:
            List[int]: The done phases.
        """
        phases = sorted(self.phases_of(tickets).items())
        found = [number for number, members in phases if members and set(members) <= done]
        self.logger.debug("%d phases are done.", len(found))
        return found
