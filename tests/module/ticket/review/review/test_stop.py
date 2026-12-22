from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.review.exception import SETicketReviewBlocked, SETicketReviewNoVerdict
from hscaffold.module.ticket.review.review import TicketReview
from tests.module.ticket.review.review.helpers import (
    OWN_FILES,
    StandInFixer,
    a_finding,
    a_repository,
    a_review,
    changes,
    record_file,
    ticket_folder,
)
from tests.module.ticket.review.review.stand_in_agent import StandInReviewAgent
from tests.module.ticket.run.helpers import TICKET


class TestTicketReviewStop:
    def _stopped(self, tmp_path: Path) -> Tuple[Path, StandInReviewAgent, StandInFixer, ReviewFinding]:
        root = a_repository(tmp_path)
        blocking = a_finding("Still wrong.")
        answers = [changes(blocking) for _ in range(TicketReview.FIX_ROUNDS_MAX + 1)]
        review, agent, fixer = a_review(root, answers)
        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(review.review())
        return root, agent, fixer, blocking

    def test_blocking_findings_left_after_the_fix_rounds_stop_the_review(self, tmp_path: Path) -> None:
        _, _, fixer, _ = self._stopped(tmp_path)
        assert len(fixer.calls) == TicketReview.FIX_ROUNDS_MAX

    def test_the_findings_file_holds_the_open_findings(self, tmp_path: Path) -> None:
        root, _, _, blocking = self._stopped(tmp_path)
        record = record_file(root).read()
        assert record is not None
        assert record.blocking == [blocking]

    def test_the_stop_is_an_event_and_no_note_is_written(self, tmp_path: Path) -> None:
        root, _, _, _ = self._stopped(tmp_path)
        events = TicketProgressFile(ticket_folder(root)).events()
        assert any("Review stopped: 1 blocking findings left" in event for event in events)
        assert not (ticket_folder(root) / "REVIEW.md").exists()

    def test_no_second_full_review_happens(self, tmp_path: Path) -> None:
        _, agent, _, _ = self._stopped(tmp_path)
        assert [mode for mode, _ in agent.calls].count(ReviewMode.FULL) == 1

    def test_a_missing_verdict_propagates_and_nothing_is_approved(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)

        agent = StandInReviewAgent(root, [SETicketReviewNoVerdict("No verdict.", "Run it again.")])
        fixer = StandInFixer()
        review = TicketReview(root, TICKET, list(OWN_FILES), fixer.fix, agent=agent)
        with pytest.raises(SETicketReviewNoVerdict):
            asyncio.run(review.review())
        assert not (ticket_folder(root) / "REVIEW.md").exists()
        assert record_file(root).read() is None
