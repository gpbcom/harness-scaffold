from __future__ import annotations

# First-party imports
from hscaffold.model.module.board.watch.catalog.enums import WatchReason

REASONS = {
    "CHOICE": "choice",
    "CLASSIFIER_FAILED": "classifier-failed",
    "DIFF_UNREADABLE": "diff-unreadable",
    "DISAGREEMENT": "disagreement",
    "DRAFT": "draft",
    "NOT_ALLOWED": "not-allowed",
    "NOT_ON_THE_DIFF": "not-on-the-diff",
    "NOT_THE_PERSONS_TICKET": "not-the-persons-ticket",
    "NO_CHANGE": "no-change",
    "NO_TICKET": "no-ticket",
    "ONE_CHANGE": "one-change",
    "OWN_ANSWER": "own-answer",
    "PENDING": "pending",
    "PROTECTED_FILE": "protected-file",
    "QUESTION": "question",
    "RESERVED_ACTION": "reserved-action",
    "SEVERAL_CHANGES": "several-changes",
    "TOO_MANY_COMMENTS": "too-many-comments",
}


class TestEnums:
    def test_the_watch_reason_holds_exactly_the_pinned_values(self) -> None:
        assert {name: member.value for name, member in WatchReason.__members__.items()} == REASONS
