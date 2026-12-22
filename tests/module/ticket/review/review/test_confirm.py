from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.record.record import ReviewRecord
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.review.review.helpers import (
    a_finding,
    a_repository,
    a_review,
    approval,
    changes,
    record_file,
    ticket_folder,
)


class TestTicketReviewConfirm:
    def test_open_blocking_findings_start_a_confirm_review_on_exactly_those(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        open_findings = [a_finding("Fix one."), a_finding("Fix two.")]
        record_file(root).write(ReviewRecord(ticket="T1.01", mode=ReviewMode.FULL, blocking=open_findings))
        review, agent, fixer = a_review(root, [approval()])
        record = asyncio.run(review.review())
        assert agent.calls == [(ReviewMode.CONFIRM, open_findings)]
        assert fixer.calls == []
        assert record.blocking == []

    @pytest.mark.parametrize("content", [None, "{not json", '{"unknown": 1}'])
    def test_a_missing_or_unparsable_findings_file_gives_a_full_review(
        self, tmp_path: Path, content: Optional[str]
    ) -> None:
        root = a_repository(tmp_path)
        if content is not None:
            path = record_file(root).path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        review, agent, _ = a_review(root, [approval()])
        asyncio.run(review.review())
        assert [mode for mode, _ in agent.calls] == [ReviewMode.FULL]

    def test_at_most_one_full_review_happens_per_run(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        first = a_finding("Fix one.")
        second = a_finding("Fix two.")
        review, agent, _ = a_review(root, [changes(first), changes(second), approval()])
        asyncio.run(review.review())
        modes = [mode for mode, _ in agent.calls]
        assert modes.count(ReviewMode.FULL) == 1
        assert ticket_folder(root).is_dir()

    def test_the_follow_ups_of_the_saved_record_are_kept_by_the_confirm_review(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        blocking = a_finding("Fix one.")
        follow_up = a_finding("Later.", blocking=False)
        record_file(root).write(
            ReviewRecord(ticket="T1.01", mode=ReviewMode.FULL, blocking=[blocking], follow_ups=[follow_up])
        )
        review, agent, _ = a_review(root, [approval()])
        record = asyncio.run(review.review())
        assert agent.calls == [(ReviewMode.CONFIRM, [blocking])]
        assert record.follow_ups == [follow_up]
        assert follow_up.text in (ticket_folder(root) / "REVIEW.md").read_text(encoding="utf-8")
        assert follow_up.text in " ".join(TicketProgressFile(ticket_folder(root)).follow_ups())
