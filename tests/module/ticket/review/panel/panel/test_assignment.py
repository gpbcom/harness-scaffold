from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.module.ticket.review.panel.panel import ReviewPanel
from tests.module.ticket.review.panel.panel.helpers import THREE_LENSES, a_finding
from tests.module.ticket.review.panel.panel.stand_in_lens_reviewer import StandInLensReviewer


class TestReviewPanelAssignment:
    def _panel(self, root: Path) -> ReviewPanel:
        return ReviewPanel(StandInLensReviewer(root, {}))

    def test_a_full_review_gives_every_lens_every_finding_in_the_order_of_the_lenses(self, tmp_path: Path) -> None:
        findings = [a_finding("tests", "first"), a_finding("safety", "second")]
        pairs = self._panel(tmp_path).assignments(THREE_LENSES, ReviewMode.FULL, findings)
        assert pairs == [(lens, findings) for lens in THREE_LENSES]

    def test_a_full_review_with_no_finding_still_runs_every_lens(self, tmp_path: Path) -> None:
        pairs = self._panel(tmp_path).assignments(THREE_LENSES, ReviewMode.FULL, [])
        assert pairs == [(lens, []) for lens in THREE_LENSES]

    def test_a_confirm_review_gives_each_lens_its_own_findings_in_their_order(self, tmp_path: Path) -> None:
        first = a_finding("security", "first")
        second = a_finding("specifications", "second")
        third = a_finding("security", "third")
        pairs = self._panel(tmp_path).assignments(THREE_LENSES, ReviewMode.CONFIRM, [first, second, third])
        assert pairs == [(ReviewLens.SPECIFICATIONS, [second]), (ReviewLens.SECURITY, [first, third])]

    def test_a_finding_of_a_lens_the_panel_was_not_given_still_reaches_that_lens_after_the_others(
        self, tmp_path: Path
    ) -> None:
        performance = a_finding("performance", "slow")
        tests = a_finding("tests", "untested")
        specifications = a_finding("specifications", "unstated")
        pairs = self._panel(tmp_path).assignments(
            [ReviewLens.SECURITY, ReviewLens.SPECIFICATIONS],
            ReviewMode.CONFIRM,
            [performance, tests, specifications],
        )
        assert pairs == [
            (ReviewLens.SPECIFICATIONS, [specifications]),
            (ReviewLens.TESTS, [tests]),
            (ReviewLens.PERFORMANCE, [performance]),
        ]

    def test_a_finding_that_names_no_lens_goes_to_the_first_lens_given(self, tmp_path: Path) -> None:
        unknown = a_finding("safety", "unsafe")
        pairs = self._panel(tmp_path).assignments(
            [ReviewLens.TESTS, ReviewLens.SECURITY], ReviewMode.CONFIRM, [unknown]
        )
        assert pairs == [(ReviewLens.TESTS, [unknown])]

    def test_a_confirm_review_with_no_finding_assigns_nothing(self, tmp_path: Path) -> None:
        assert self._panel(tmp_path).assignments(THREE_LENSES, ReviewMode.CONFIRM, []) == []
