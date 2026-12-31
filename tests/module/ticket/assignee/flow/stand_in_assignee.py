from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.core.exception.base_exceptions import SEError
from hscaffold.module.ticket.assignee.assignee import TicketAssignee


class StandInAssignee(TicketAssignee):
    """A claim that asks nobody: it records each call and answers what it was told to.

    Attributes:
        own (Optional[List[str]]): The tickets the person holds, every ticket when ``None``.
        error (Optional[SEError]): The error ``ensure`` raises, none when ``None``.
        calls (List[List[str]]): The ticket IDs of each ``ensure`` call, in order.
    """

    def __init__(self, root: Path, own: Optional[Sequence[str]] = None, error: Optional[SEError] = None) -> None:
        super().__init__(root)
        self.own = list(own) if own is not None else None
        self.error = error
        self.calls: List[List[str]] = []

    def active(self) -> bool:
        return True

    async def ensure(self, ticket_ids: Sequence[str]) -> List[str]:
        self.calls.append(list(ticket_ids))
        if self.error is not None:
            raise self.error
        return [ticket_id for ticket_id in ticket_ids if self.own is None or ticket_id in self.own]

    async def require(self, ticket_id: str) -> None:
        await super().require(ticket_id)
