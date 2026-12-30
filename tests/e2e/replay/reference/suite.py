"""The suite of frozen reference tickets a release replays (REQ-T11-07)."""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from tests.e2e.replay.reference.ticket import FrozenTicket


class ReferenceSuite:
    """Three to five frozen reference tickets, replayed together.

    Attributes:
        TICKETS_MIN (ClassVar[int]): The fewest tickets of a suite.
        TICKETS_MAX (ClassVar[int]): The most tickets of a suite.
        names (List[str]): The folder names of the tickets, in order.
        folder (Path): The folder of the frozen tickets.
    """

    TICKETS_MIN: ClassVar[int] = 3
    TICKETS_MAX: ClassVar[int] = 5

    def __init__(self, names: Sequence[str], folder: Optional[Path] = None) -> None:
        """Choose the tickets of the suite.

        Args:
            names (Sequence[str]): The folder names of the tickets, in order.
            folder (Optional[Path]): The folder of the frozen tickets, ``FrozenTicket.FOLDER`` when not given.
        """
        self.names = list(names)
        self.folder = folder if folder else FrozenTicket.FOLDER

    ############################
    # Publicly Exposed Methods #
    ############################

    def tickets(self) -> List[FrozenTicket]:
        """Read the tickets of the suite.

        Returns:
            List[FrozenTicket]: One ticket per name, in order.

        Raises:
            ValueError: If a ticket's descriptor is missing or holds no mapping.
        """
        return [FrozenTicket(name, self.folder) for name in self.names]

    def check(self) -> None:
        """Check that the suite can be replayed.

        Raises:
            ValueError: If the count is out of bounds, a name or an id repeats, or a ticket is incomplete.
        """
        if not self.TICKETS_MIN <= len(self.names) <= self.TICKETS_MAX:
            raise ValueError(
                f"Invalid ticket count: {len(self.names)}. Must be in [{self.TICKETS_MIN}, {self.TICKETS_MAX}]."
            )
        repeated = sorted({name for name in self.names if self.names.count(name) > 1})
        if repeated:
            raise ValueError(f"Invalid ticket names: {repeated!r}. Must not repeat.")
        ids: List[str] = []
        for ticket in self.tickets():
            ticket.check()
            if ticket.ticket_id() in ids:
                raise ValueError(f"Invalid ticket id: {ticket.ticket_id()!r}. Must not repeat.")
            ids.append(ticket.ticket_id())
