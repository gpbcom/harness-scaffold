from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.record.record import ReviewRecord
from hscaffold.module.ticket.review.exception import SETicketReviewBlocked
from hscaffold.module.ticket.review.review import TicketReview
from tests.module.ticket.review.review.helpers import (
    a_repository,
    approval,
    changes,
    record_file,
    ticket_folder,
)
from tests.module.ticket.review.review.lensed.helpers import (
    THREE_LENSES,
    a_lens_finding,
    a_lensed_review,
    in_lens_order,
)


class TestLensedConfirmReview:
    def test_the_confirm_round_runs_only_the_lenses_with_a_blocking_finding_each_with_its_own(
        self, tmp_path: Path
    ) -> None:
        root = a_repository(tmp_path)
        tests = a_lens_finding(ReviewLens.TESTS, "A test is missing.")
        security = a_lens_finding(ReviewLens.SECURITY, "A secret is logged.")
        later = a_lens_finding(ReviewLens.SPECIFICATIONS, "Later.", False)
        script = {
            ReviewLens.SPECIFICATIONS: [approval(later)],
            ReviewLens.TESTS: [changes(tests), approval()],
            ReviewLens.SECURITY: [changes(security), approval()],
        }
        review, agent, _ = a_lensed_review(root, THREE_LENSES, script)
        asyncio.run(review.review())
        assert in_lens_order(agent.calls[len(THREE_LENSES) :]) == [
            (ReviewLens.TESTS, ReviewMode.CONFIRM, [tests]),
            (ReviewLens.SECURITY, ReviewMode.CONFIRM, [security]),
        ]

    def test_a_lens_confirmed_in_one_round_is_not_asked_in_the_next(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        first = a_lens_finding(ReviewLens.TESTS, "A test is missing.")
        second = a_lens_finding(ReviewLens.TESTS, "The test proves nothing.")
        security = a_lens_finding(ReviewLens.SECURITY, "A secret is logged.")
        script = {
            ReviewLens.SPECIFICATIONS: [approval()],
            ReviewLens.TESTS: [changes(first), changes(second), approval()],
            ReviewLens.SECURITY: [changes(security), approval()],
        }
        review, agent, fixer = a_lensed_review(root, THREE_LENSES, script)
        asyncio.run(review.review())
        assert fixer.calls == [[first, security], [second]]
        assert agent.calls[len(THREE_LENSES) + 2 :] == [(ReviewLens.TESTS, ReviewMode.CONFIRM, [second])]

    def test_a_re_run_with_open_findings_confirms_exactly_their_lenses_and_runs_no_full_review(
        self, tmp_path: Path
    ) -> None:
        root = a_repository(tmp_path)
        tests = a_lens_finding(ReviewLens.TESTS, "A test is missing.")
        security = a_lens_finding(ReviewLens.SECURITY, "A secret is logged.")
        record_file(root).write(ReviewRecord(ticket="T1.01", mode=ReviewMode.FULL, blocking=[tests, security]))
        script = {ReviewLens.TESTS: [approval()], ReviewLens.SECURITY: [approval()]}
        review, agent, fixer = a_lensed_review(root, THREE_LENSES, script)
        record = asyncio.run(review.review())
        assert in_lens_order(agent.calls) == [
            (ReviewLens.TESTS, ReviewMode.CONFIRM, [tests]),
            (ReviewLens.SECURITY, ReviewMode.CONFIRM, [security]),
        ]
        assert fixer.calls == []
        assert record.blocking == []

    def test_blocking_findings_left_after_the_fix_rounds_stop_the_review_and_keep_their_lens(
        self, tmp_path: Path
    ) -> None:
        root = a_repository(tmp_path)
        tests = a_lens_finding(ReviewLens.TESTS, "A test is missing.")
        security = a_lens_finding(ReviewLens.SECURITY, "A secret is logged.")
        rounds = TicketReview.FIX_ROUNDS_MAX + 1
        script = {
            ReviewLens.SPECIFICATIONS: [approval()],
            ReviewLens.TESTS: [changes(tests) for _ in range(rounds)],
            ReviewLens.SECURITY: [changes(security) for _ in range(rounds)],
        }
        review, _, fixer = a_lensed_review(root, THREE_LENSES, script)
        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(review.review())
        assert len(fixer.calls) == TicketReview.FIX_ROUNDS_MAX
        record = record_file(root).read()
        assert record is not None
        assert [(finding.lens, finding.text) for finding in record.blocking] == [
            ("tests", tests.text),
            ("security", security.text),
        ]
        assert not (ticket_folder(root) / "REVIEW.md").exists()

    def test_follow_ups_of_any_round_never_hold_the_approval(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        blocking = a_lens_finding(ReviewLens.TESTS, "A test is missing.")
        first = a_lens_finding(ReviewLens.SECURITY, "Harden later.", False)
        second = a_lens_finding(ReviewLens.TESTS, "Rename the test later.", False)
        script = {
            ReviewLens.SPECIFICATIONS: [approval()],
            ReviewLens.TESTS: [changes(blocking), approval(second)],
            ReviewLens.SECURITY: [approval(first)],
        }
        review, _, fixer = a_lensed_review(root, THREE_LENSES, script)
        record = asyncio.run(review.review())
        assert fixer.calls == [[blocking]]
        assert record.blocking == []
        assert record.follow_ups == [first, second]
