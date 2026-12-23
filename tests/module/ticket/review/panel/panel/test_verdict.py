from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.enums import ReviewDecision, ReviewMode
from hscaffold.module.ticket.review.exception import SETicketReviewNoVerdict
from tests.module.ticket.review.panel.panel.helpers import THREE_LENSES, a_finding, an_answer, give_verdict
from tests.module.ticket.review.panel.panel.stand_in_lens_reviewer import StandInLensReviewer


class TestReviewPanelVerdict:
    def test_the_reviewer_of_each_lens_is_called_once_with_its_own_findings(self, tmp_path: Path) -> None:
        findings = [a_finding(lens.value, f"open-{lens.value}") for lens in THREE_LENSES]
        reviewer = StandInLensReviewer(tmp_path, {lens: an_answer() for lens in THREE_LENSES})
        give_verdict(reviewer, ReviewMode.CONFIRM, findings)
        assert sorted(reviewer.calls, key=lambda call: THREE_LENSES.index(call[0])) == [
            (lens, ReviewMode.CONFIRM, [finding]) for lens, finding in zip(THREE_LENSES, findings, strict=True)
        ]

    def test_the_findings_are_merged_in_assignment_order_and_set_to_the_lens_of_their_reviewer(
        self, tmp_path: Path
    ) -> None:
        reviewer = StandInLensReviewer(
            tmp_path,
            {
                ReviewLens.SPECIFICATIONS: an_answer(a_finding("readability", "one"), a_finding("tests", "two")),
                ReviewLens.TESTS: an_answer(a_finding("specifications", "three", blocking=False)),
                ReviewLens.SECURITY: an_answer(a_finding("safety", "four")),
            },
        )
        answer = give_verdict(reviewer)
        assert [(finding.lens, finding.text) for finding in answer.findings] == [
            ("specifications", "one"),
            ("specifications", "two"),
            ("tests", "three"),
            ("security", "four"),
        ]

    def test_two_lenses_that_report_the_same_text_keep_both_findings(self, tmp_path: Path) -> None:
        script = {lens: an_answer(a_finding(lens.value, "same")) for lens in THREE_LENSES}
        answer = give_verdict(StandInLensReviewer(tmp_path, script))
        assert [(finding.lens, finding.text) for finding in answer.findings] == [
            (lens.value, "same") for lens in THREE_LENSES
        ]

    @pytest.mark.parametrize(
        ("blocking", "decision"),
        [(True, ReviewDecision.CHANGES), (False, ReviewDecision.APPROVE)],
    )
    def test_the_verdict_asks_for_changes_only_when_a_merged_finding_is_blocking(
        self, tmp_path: Path, blocking: bool, decision: ReviewDecision
    ) -> None:
        script = {
            ReviewLens.SPECIFICATIONS: an_answer(),
            ReviewLens.TESTS: an_answer(a_finding("tests", "note", blocking=False)),
            ReviewLens.SECURITY: an_answer(a_finding("security", "last", blocking=blocking)),
        }
        assert give_verdict(StandInLensReviewer(tmp_path, script)).verdict is decision

    @pytest.mark.parametrize("max_agents", [None, 1])
    def test_a_lens_that_fails_raises_its_own_error_once_every_other_lens_has_finished(
        self, tmp_path: Path, max_agents: Optional[int]
    ) -> None:
        failure = SETicketReviewNoVerdict("The reviewer gave no verdict.", "Run the review again.")
        reviewer = StandInLensReviewer(
            tmp_path,
            {ReviewLens.SPECIFICATIONS: failure, ReviewLens.TESTS: an_answer(), ReviewLens.SECURITY: an_answer()},
        )
        with pytest.raises(SETicketReviewNoVerdict) as raised:
            give_verdict(reviewer, max_agents=max_agents)
        assert raised.value is failure
        assert sorted(reviewer.finished) == sorted(THREE_LENSES)

    @pytest.mark.parametrize(
        ("lenses", "first"),
        [
            ([ReviewLens.SPECIFICATIONS, ReviewLens.TESTS, ReviewLens.SECURITY], ReviewLens.TESTS),
            ([ReviewLens.SECURITY, ReviewLens.TESTS, ReviewLens.SPECIFICATIONS], ReviewLens.SECURITY),
        ],
    )
    def test_of_several_failing_lenses_the_first_in_assignment_order_wins(
        self, tmp_path: Path, lenses: List[ReviewLens], first: ReviewLens
    ) -> None:
        failures = {
            lens: SETicketReviewNoVerdict(f"The {lens.value} reviewer gave no verdict.", "Run the review again.")
            for lens in (ReviewLens.TESTS, ReviewLens.SECURITY)
        }
        reviewer = StandInLensReviewer(tmp_path, {ReviewLens.SPECIFICATIONS: an_answer(), **failures})
        reviewer.delays_s = {first: 0.05}
        with pytest.raises(SETicketReviewNoVerdict) as raised:
            give_verdict(reviewer, lenses=lenses)
        assert raised.value is failures[first]

    def test_a_confirm_review_with_no_finding_approves_without_calling_any_reviewer(self, tmp_path: Path) -> None:
        reviewer = StandInLensReviewer(tmp_path, {})
        answer = give_verdict(reviewer, ReviewMode.CONFIRM)
        assert answer.verdict is ReviewDecision.APPROVE
        assert answer.findings == []
        assert reviewer.calls == []
