from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Tuple

from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.record.record import ReviewRecord
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.review.review.helpers import (
    StandInFixer,
    a_finding,
    a_repository,
    a_review,
    approval,
    changes,
    record_file,
    ticket_folder,
)
from tests.module.ticket.review.review.stand_in_agent import StandInReviewAgent


class TestTicketReviewRound:
    def _run(
        self, tmp_path: Path
    ) -> Tuple[Path, ReviewRecord, StandInReviewAgent, StandInFixer, ReviewFinding, ReviewFinding]:
        root = a_repository(tmp_path)
        blocking = a_finding("Fix the name.")
        follow_up = a_finding("Rename later.", blocking=False)
        review, agent, fixer = a_review(root, [changes(blocking, follow_up), approval()])
        record = asyncio.run(review.review())
        return root, record, agent, fixer, blocking, follow_up

    def test_one_full_review_then_one_fix_round_then_one_confirm_review(self, tmp_path: Path) -> None:
        _, _, agent, fixer, blocking, _ = self._run(tmp_path)
        assert [mode for mode, _ in agent.calls] == [ReviewMode.FULL, ReviewMode.CONFIRM]
        assert fixer.calls == [[blocking]]
        assert agent.calls[1][1] == [blocking]

    def test_the_record_has_no_blocking_finding_left(self, tmp_path: Path) -> None:
        root, record, _, _, _, follow_up = self._run(tmp_path)
        assert record.blocking == []
        assert record.follow_ups == [follow_up]
        assert record_file(root).read() == record

    def test_the_review_note_is_written(self, tmp_path: Path) -> None:
        root, _, _, _, _, _ = self._run(tmp_path)
        assert (ticket_folder(root) / "REVIEW.md").is_file()

    def test_the_follow_up_is_listed_in_the_progress_file(self, tmp_path: Path) -> None:
        root, _, _, _, _, follow_up = self._run(tmp_path)
        assert follow_up.text in " ".join(TicketProgressFile(ticket_folder(root)).follow_ups())

    def test_the_approval_is_recorded_as_an_event(self, tmp_path: Path) -> None:
        root, _, _, _, _, _ = self._run(tmp_path)
        events = TicketProgressFile(ticket_folder(root)).events()
        assert any("Review approved: 1 follow-ups" in event for event in events)
