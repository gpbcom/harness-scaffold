from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.module.board.babysit.qa.qa import RoundQa


class QaRecorder(RoundQa):
    """A QA fleet that gives a set verdict, a passing one unless told otherwise."""

    def __init__(self) -> None:
        super().__init__()
        self.calls: List[str] = []
        self.result = CommitVerdict.model_validate(
            {
                "commit": "a" * 40,
                "passed": True,
                "reason": "pass",
                "release_status": "pass",
                "run_id": "r1-0123456789ab-a1",
            }
        )

    async def verdict(self, config: HarnessConfig, watch: PullRequestWatch, ticket_id: str) -> CommitVerdict:
        self.calls.append(ticket_id)
        return self.result
