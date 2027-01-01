from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.exception import SEBabysitError
from hscaffold.module.board.babysit.push.push import RoundPush


class PushRecorder(RoundPush):
    """A push that records each call and gives a set commit, or raises a set error."""

    COMMIT: ClassVar[str] = "c" * 40

    def __init__(self, root: Path, host: GitHostAdapter) -> None:
        super().__init__(root, host)
        self.calls: List[Tuple[int, str, str, List[str]]] = []
        self.error: Optional[SEBabysitError] = None

    async def push(self, watch: PullRequestWatch, ticket_id: str, round_id: str, paths: Sequence[str]) -> str:
        self.calls.append((watch.number, ticket_id, round_id, list(paths)))
        if self.error is not None:
            raise self.error
        return self.COMMIT
