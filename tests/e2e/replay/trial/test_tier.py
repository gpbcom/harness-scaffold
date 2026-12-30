from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List

# Third-party imports
import pytest

# First-party imports
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.replay.comparison.comparison import ReplayComparison
from tests.e2e.replay.trial.tier import TierTrial


class TestTierTrial:
    BETTER: ClassVar[Dict[str, str]] = {
        "done-passed": "higher",
        "tokens": "lower",
        "cost-usd": "lower",
        "time-s": "lower",
        "rework-rounds": "lower",
        "review-findings": "lower",
    }
    FLAG_MEASURES: ClassVar[List[str]] = ["done-passed", "review-findings"]
    TICKETS: ClassVar[List[str]] = ["reading", "archive"]
    VALUES: ClassVar[Dict[str, float]] = {
        "done-passed": 1.0,
        "tokens": 1000.0,
        "cost-usd": 2.0,
        "time-s": 60.0,
        "rework-rounds": 1.0,
        "review-findings": 3.0,
    }
    ROLES: ClassVar[Dict[str, str]] = {"planner": "strong", "implementer": "strong", "reviewer": "strong"}

    @staticmethod
    def a_trial(baseline_tier: str = "strong") -> TierTrial:
        better = TestTierTrial.BETTER
        comparison = ReplayComparison(better, list(better), TestTierTrial.FLAG_MEASURES)
        return TierTrial(comparison, baseline_tier)

    @staticmethod
    def spreads(contender: str, medians: Dict[str, float], margin: float = 0.0) -> List[MeasureSpread]:
        return [
            MeasureSpread(contender, ticket, measure, value, value - margin, value + margin, 2)
            for ticket in TestTierTrial.TICKETS
            for measure, value in medians.items()
        ]

    def test_a_trial_takes_the_strong_tier_as_its_baseline_by_default(self) -> None:
        comparison = ReplayComparison(self.BETTER, list(self.BETTER), self.FLAG_MEASURES)

        assert TierTrial(comparison).baseline_tier == "strong"

    def test_a_baseline_with_every_role_on_the_strong_tier_passes(self) -> None:
        self.a_trial().check_baseline(dict(self.ROLES))

    def test_the_baseline_tier_is_the_one_the_trial_was_built_with(self) -> None:
        self.a_trial("standard").check_baseline({"planner": "standard", "reviewer": "standard"})

    def test_a_baseline_refuses_the_first_role_on_another_tier_by_name(self) -> None:
        tiers = {"planner": "strong", "implementer": "standard", "reviewer": "fast"}

        with pytest.raises(ValueError, match="implementer") as refusal:
            self.a_trial().check_baseline(tiers)

        assert "reviewer" not in str(refusal.value)

    def test_an_empty_baseline_is_refused(self) -> None:
        with pytest.raises(ValueError, match=r"\S"):
            self.a_trial().check_baseline({})

    @pytest.mark.parametrize("role", ["planner", "implementer", "reviewer"])
    def test_the_changed_role_is_the_one_whose_tier_differs(self, role: str) -> None:
        trial = {**self.ROLES, role: "standard"}

        assert self.a_trial().changed_role(dict(self.ROLES), trial) == role

    @pytest.mark.parametrize(
        "trial",
        [
            {"planner": "strong", "implementer": "strong", "reviewer": "strong"},
            {"planner": "standard", "implementer": "standard", "reviewer": "strong"},
            {"planner": "standard", "implementer": "strong"},
            {"planner": "standard", "implementer": "strong", "reviewer": "strong", "doc-writer": "strong"},
            {"planner": "standard", "implementer": "strong", "doc-writer": "strong"},
        ],
        ids=["no-change", "two-changes", "role-missing", "role-added", "role-renamed"],
    )
    def test_anything_but_one_changed_role_among_the_same_roles_is_refused(self, trial: Dict[str, str]) -> None:
        with pytest.raises(ValueError, match=r"\S"):
            self.a_trial().changed_role(dict(self.ROLES), trial)

    def test_a_trial_equal_to_the_baseline_is_kept(self) -> None:
        baseline = self.spreads("strong", self.VALUES)

        assert self.a_trial().kept(baseline, self.spreads("smaller", self.VALUES)) is True

    def test_a_trial_on_the_edge_of_the_baseline_spread_is_kept(self) -> None:
        baseline = self.spreads("strong", self.VALUES, margin=0.5)
        trial = {
            measure: value - 0.5 if self.BETTER[measure] == "higher" else value + 0.5
            for measure, value in self.VALUES.items()
        }

        assert self.a_trial().kept(baseline, self.spreads("smaller", trial)) is True

    def test_a_cheaper_and_better_trial_is_kept(self) -> None:
        baseline = self.spreads("strong", self.VALUES)
        trial = {**self.VALUES, "tokens": 500.0, "cost-usd": 0.5, "time-s": 30.0, "review-findings": 1.0}

        assert self.a_trial().kept(baseline, self.spreads("smaller", trial)) is True

    @pytest.mark.parametrize(
        ("measure", "value"),
        [
            ("done-passed", 0.0),
            ("tokens", 1200.0),
            ("cost-usd", 3.0),
            ("time-s", 90.0),
            ("rework-rounds", 2.0),
            ("review-findings", 5.0),
        ],
    )
    def test_a_cheaper_trial_worse_on_any_measure_beyond_the_spread_is_not_kept(
        self, measure: str, value: float
    ) -> None:
        baseline = self.spreads("strong", self.VALUES, margin=0.5)
        cheaper = {**self.VALUES, "tokens": 500.0, "cost-usd": 0.5, measure: value}

        assert self.a_trial().kept(baseline, self.spreads("smaller", cheaper)) is False

    def test_a_trial_worse_on_one_ticket_only_is_not_kept(self) -> None:
        baseline = self.spreads("strong", self.VALUES)
        trial = [
            spread._replace(median=2000.0, low=2000.0, high=2000.0)
            if (spread.sample, spread.measure) == ("archive", "tokens")
            else spread
            for spread in self.spreads("smaller", self.VALUES)
        ]

        assert self.a_trial().kept(baseline, trial) is False
