from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Tuple, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.record.record import ReviewRecord
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.review.choice.choice import ReviewLensChoice
from hscaffold.module.ticket.review.exception import SETicketReviewError, SETicketReviewNoVerdict
from tests.module.ticket.review.review.helpers import (
    StandInFixer,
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
from tests.module.ticket.review.review.lensed.stand_in_lens_agent import StandInLensAgent
from tests.module.ticket.run.helpers import git


class TestLensedFullReview:
    def _approved_with_follow_ups(self, tmp_path: Path) -> Tuple[Path, ReviewRecord, StandInLensAgent]:
        root = a_repository(tmp_path)
        script = {lens: [approval(a_lens_finding(lens, f"Later {lens.value}.", False))] for lens in THREE_LENSES}
        review, agent, _ = a_lensed_review(root, THREE_LENSES, script)
        return root, asyncio.run(review.review()), agent

    def test_each_lens_is_called_once_in_full_mode_with_no_finding(self, tmp_path: Path) -> None:
        _, _, agent = self._approved_with_follow_ups(tmp_path)
        assert in_lens_order(agent.calls) == [(lens, ReviewMode.FULL, []) for lens in THREE_LENSES]

    def test_the_reviewers_of_every_lens_run_at_once(self, tmp_path: Path) -> None:
        _, _, agent = self._approved_with_follow_ups(tmp_path)
        assert agent.peak == len(THREE_LENSES)

    def test_the_record_merges_the_follow_ups_of_every_lens_each_naming_its_lens(self, tmp_path: Path) -> None:
        root, record, _ = self._approved_with_follow_ups(tmp_path)
        assert record.blocking == []
        assert [(finding.lens, finding.text) for finding in record.follow_ups] == [
            (lens.value, f"Later {lens.value}.") for lens in THREE_LENSES
        ]
        assert record_file(root).read() == record

    def test_the_note_is_written_and_the_follow_ups_are_in_the_progress_file(self, tmp_path: Path) -> None:
        root, record, _ = self._approved_with_follow_ups(tmp_path)
        note = (ticket_folder(root) / "REVIEW.md").read_text(encoding="utf-8")
        assert all(finding.text in note for finding in record.follow_ups)
        assert TicketProgressFile(ticket_folder(root)).follow_ups() == [finding.text for finding in record.follow_ups]

    def test_the_blocking_findings_of_two_lenses_go_to_the_fixer_in_one_round(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        tests = a_lens_finding(ReviewLens.TESTS, "A test is missing.")
        security = a_lens_finding(ReviewLens.SECURITY, "A secret is logged.")
        script = {
            ReviewLens.SPECIFICATIONS: [approval()],
            ReviewLens.TESTS: [changes(tests), approval()],
            ReviewLens.SECURITY: [changes(security), approval()],
        }
        review, _, fixer = a_lensed_review(root, THREE_LENSES, script)
        asyncio.run(review.review())
        assert fixer.calls == [[tests, security]]

    def test_a_lens_without_a_verdict_stops_the_review_and_approves_nothing(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        script: Dict[ReviewLens, List[Union[ReviewAnswer, SETicketReviewError]]] = {
            ReviewLens.SPECIFICATIONS: [approval()],
            ReviewLens.TESTS: [SETicketReviewNoVerdict("No verdict.", "Run it again.")],
            ReviewLens.SECURITY: [approval()],
        }
        review, _, fixer = a_lensed_review(root, THREE_LENSES, script, StandInFixer())
        with pytest.raises(SETicketReviewNoVerdict):
            asyncio.run(review.review())
        assert fixer.calls == []
        assert not (ticket_folder(root) / "REVIEW.md").exists()
        assert record_file(root).read() is None

    def test_the_shipped_default_pack_runs_one_reviewer_with_the_specifications_lens(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        script = {ReviewLens.SPECIFICATIONS: [approval()]}
        review, agent, _ = a_lensed_review(root, ReviewLensChoice(), script)
        asyncio.run(review.review())
        assert agent.calls == [(ReviewLens.SPECIFICATIONS, ReviewMode.FULL, [])]

    def test_the_approval_of_every_lens_makes_no_commit_and_gives_no_push_approval(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        commits = git(root, "rev-list", "--count", "HEAD")
        review, _, _ = a_lensed_review(root, THREE_LENSES, {lens: [approval()] for lens in THREE_LENSES})
        asyncio.run(review.review())
        assert git(root, "rev-list", "--count", "HEAD") == commits
        progress = TicketProgressFile(ticket_folder(root))
        assert "**Push:**" not in (ticket_folder(root) / "PROGRESS.md").read_text(encoding="utf-8")
        assert not any(event.startswith("Push ") for event in progress.events())
