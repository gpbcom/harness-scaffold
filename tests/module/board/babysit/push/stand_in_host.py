from __future__ import annotations

# Standard library imports
from typing import Optional

# First-party imports
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from tests.module.board.watch.watch.fake.host import WatchHost


class PushHost(WatchHost):
    """A recording host that serves one set pull request."""

    def serve(self, number: int, head_commit: Optional[str], state: PullRequestState = PullRequestState.OPEN) -> None:
        self.pulls[number] = PullRequest(
            number=number,
            address=f"https://fake.example/pull/{number}",
            head="feature/T1.01",
            base="develop",
            state=state,
            head_commit=head_commit,
        )
