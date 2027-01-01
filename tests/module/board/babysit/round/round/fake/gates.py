from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# First-party imports
from hscaffold.module.board.babysit.gate.gate import TicketGates


class GatesRecorder(TicketGates):
    """Gates that answer as set and record every call, without touching a ticket."""

    def __init__(self, root: Path) -> None:
        super().__init__(root)
        self.calls: List[Tuple[str, str]] = []
        self.plan_is_approved = False
        self.push_is_approved = False

    def named(self, operation: str) -> List[str]:
        return [ticket for name, ticket in self.calls if name == operation]

    def plan_approved(self, ticket_id: str) -> bool:
        self.calls.append(("plan_approved", ticket_id))
        return self.plan_is_approved

    def await_review(self, ticket_id: str) -> None:
        self.calls.append(("await_review", ticket_id))

    async def approve_plan(self, ticket_id: str) -> None:
        self.calls.append(("approve_plan", ticket_id))

    async def push_approved(self, ticket_id: str) -> bool:
        self.calls.append(("push_approved", ticket_id))
        return self.push_is_approved
