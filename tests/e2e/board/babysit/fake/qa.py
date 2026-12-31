from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.model.module.qa.enums import ReleaseStatus
from hscaffold.module.board.babysit.qa.qa import RoundQa


class ScriptedQa(RoundQa):
    """A fleet that runs nothing: it answers with the verdict of ``reason``, and records each ticket asked."""

    RUN_ID: ClassVar[str] = "1.0.0-0123456789ab-a1"
    FINGERPRINT: ClassVar[str] = "bug-0123456789abcdef"

    def __init__(self) -> None:
        super().__init__()
        self.reason = CommitVerdictReason.PASS
        self.asked: List[str] = []

    async def verdict(self, config: HarnessConfig, watch: PullRequestWatch, ticket_id: str) -> CommitVerdict:
        assert watch.head_sha is not None
        self.asked.append(ticket_id)
        statuses = {
            CommitVerdictReason.PASS: ReleaseStatus.PASS,
            CommitVerdictReason.NEW_FINDING: ReleaseStatus.PASS_WITH_FINDINGS,
            CommitVerdictReason.BLOCKED: ReleaseStatus.BLOCKED,
            CommitVerdictReason.ABORTED: ReleaseStatus.ABORTED,
        }
        found = [self.FINGERPRINT] if self.reason is CommitVerdictReason.NEW_FINDING else []
        return CommitVerdict(
            commit=watch.head_sha,
            passed=self.reason is CommitVerdictReason.PASS,
            reason=self.reason,
            release_status=statuses[self.reason],
            run_id=self.RUN_ID,
            new_fingerprints=found,
        )
