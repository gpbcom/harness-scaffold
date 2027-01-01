from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.module.board.babysit.clean.clean import RoundWorktrees


class WorktreesRecorder(RoundWorktrees):
    """Worktrees that are only recorded as removed."""

    def __init__(self, root: Path) -> None:
        super().__init__(root)
        self.calls: List[str] = []

    async def remove(self, ticket_id: str) -> List[Path]:
        self.calls.append(ticket_id)
        return []
