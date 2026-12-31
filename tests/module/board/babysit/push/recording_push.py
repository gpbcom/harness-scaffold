from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Sequence, Tuple

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.module.board.babysit.push.push import RoundPush


class RecordingPush(RoundPush):
    """A round push that records what it would commit and returns a set commit, without touching Git."""

    COMMIT: ClassVar[str] = "f1f1f1f"

    def __init__(self, root: Path, host: GitHostAdapter) -> None:
        super().__init__(root, host)
        self.commits: List[Tuple[str, str, List[str]]] = []

    async def commit_and_push(self, ticket_id: str, subject: str, paths: Sequence[str]) -> str:
        self.commits.append((ticket_id, subject, list(paths)))
        return self.COMMIT
