from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.replay.comparison.comparison import ReplayComparison
from tests.e2e.replay.trial.addition import AdditionTrial


class TestAdditionTrial:
    BETTER: ClassVar[Dict[str, str]] = {
        "done-passed": "higher",
        "tokens": "lower",
        "cost-usd": "lower",
        "time-s": "lower",
        "rework-rounds": "lower",
        "review-findings": "lower",
    }
    FLAG_MEASURES: ClassVar[List[str]] = ["done-passed", "review-findings"]
    MEASURES: ClassVar[Tuple[str, ...]] = ("done-passed", "review-findings", "cost-usd")
    WITHOUT: ClassVar[Dict[str, Tuple[float, float, float]]] = {
        "reading": (1.0, 2.0, 1.0),
        "archive": (1.0, 3.0, 2.0),
    }

    @staticmethod
    def a_trial(finding_cost_max_usd: float = 1.0) -> AdditionTrial:
        better = TestAdditionTrial.BETTER
        comparison = ReplayComparison(better, list(better), TestAdditionTrial.FLAG_MEASURES)
        return AdditionTrial(comparison, finding_cost_max_usd)

    @staticmethod
    def spreads(contender: str, tickets: Dict[str, Tuple[float, float, float]]) -> List[MeasureSpread]:
        return [
            MeasureSpread(contender, ticket, measure, value, value, value, 2)
            for ticket, values in tickets.items()
            for measure, value in zip(TestAdditionTrial.MEASURES, values, strict=True)
        ]

    @staticmethod
    def without_addition() -> List[MeasureSpread]:
        return TestAdditionTrial.spreads("without", TestAdditionTrial.WITHOUT)

    @staticmethod
    def with_addition(reading: Tuple[float, float, float], archive: Tuple[float, float, float]) -> List[MeasureSpread]:
        return TestAdditionTrial.spreads("with", {"reading": reading, "archive": archive})

    def test_the_gain_sums_the_extra_findings_and_the_extra_cost_over_the_tickets(self) -> None:
        with_addition = self.with_addition((1.0, 4.0, 1.5), (1.0, 4.0, 2.25))

        assert self.a_trial().gain(self.without_addition(), with_addition) == (3.0, 0.75)

    def test_the_gain_is_negative_when_the_addition_finds_less_and_costs_less(self) -> None:
        with_addition = self.with_addition((1.0, 1.0, 0.5), (1.0, 3.0, 1.75))

        assert self.a_trial().gain(self.without_addition(), with_addition) == (-1.0, -0.75)

    @pytest.mark.parametrize(
        ("reading", "archive"),
        [
            ((1.0, 4.0, 2.0), (1.0, 3.0, 2.0)),
            ((1.0, 4.0, 2.0), (1.0, 4.0, 3.0)),
            ((1.0, 6.0, 3.5), (1.0, 3.0, 2.0)),
            ((1.0, 3.0, 0.5), (1.0, 3.0, 2.0)),
        ],
        ids=["within-the-ceiling", "at-the-ceiling", "summed-over-the-tickets", "cheaper"],
    )
    def test_an_addition_that_finds_more_within_the_cost_ceiling_enters(
        self, reading: Tuple[float, float, float], archive: Tuple[float, float, float]
    ) -> None:
        with_addition = self.with_addition(reading, archive)

        assert self.a_trial().enters(self.without_addition(), with_addition) is True

    @pytest.mark.parametrize(
        ("reading", "archive"),
        [
            ((1.0, 2.0, 1.0), (1.0, 3.0, 2.0)),
            ((1.0, 2.0, 0.5), (1.0, 3.0, 1.5)),
            ((1.0, 1.0, 0.5), (1.0, 3.0, 2.0)),
            ((1.0, 4.0, 1.0), (1.0, 1.0, 2.0)),
        ],
        ids=["the-same", "cheaper", "fewer", "fewer-over-the-tickets-as-a-whole"],
    )
    def test_an_addition_that_finds_nothing_more_does_not_enter(
        self, reading: Tuple[float, float, float], archive: Tuple[float, float, float]
    ) -> None:
        with_addition = self.with_addition(reading, archive)

        assert self.a_trial().enters(self.without_addition(), with_addition) is False

    @pytest.mark.parametrize(("finding_cost_max_usd", "entered"), [(0.5, False), (1.0, False), (2.0, True)])
    def test_an_addition_enters_only_when_each_extra_finding_costs_at_most_the_ceiling(
        self, finding_cost_max_usd: float, entered: bool
    ) -> None:
        with_addition = self.with_addition((1.0, 3.0, 2.5), (1.0, 3.0, 2.0))

        assert self.a_trial(finding_cost_max_usd).enters(self.without_addition(), with_addition) is entered

    def test_an_addition_with_a_worse_done_check_on_one_ticket_does_not_enter(self) -> None:
        with_addition = self.with_addition((1.0, 5.0, 1.0), (0.0, 3.0, 2.0))

        assert self.a_trial().enters(self.without_addition(), with_addition) is False

    @pytest.mark.parametrize("method", ["gain", "enters"])
    @pytest.mark.parametrize("measure", ["review-findings", "cost-usd"])
    @pytest.mark.parametrize("lacking", [("without",), ("with",), ("without", "with")], ids="-".join)
    def test_a_side_that_lacks_a_needed_measure_for_a_ticket_is_refused(
        self, method: str, measure: str, lacking: Tuple[str, ...]
    ) -> None:
        sides = {
            "without": self.without_addition(),
            "with": self.with_addition((1.0, 4.0, 1.5), (1.0, 4.0, 2.25)),
        }
        for side in lacking:
            sides[side] = [spread for spread in sides[side] if (spread.sample, spread.measure) != ("archive", measure)]

        with pytest.raises(ValueError, match=r"\S"):
            getattr(self.a_trial(), method)(sides["without"], sides["with"])

    @pytest.mark.parametrize("method", ["gain", "enters"])
    @pytest.mark.parametrize(
        "tickets",
        [("reading",), ("reading", "monthly"), ("reading", "archive", "monthly")],
        ids=["one-missing", "one-replaced", "one-added"],
    )
    def test_two_sides_with_different_tickets_are_refused(self, method: str, tickets: Tuple[str, ...]) -> None:
        with_addition = self.spreads("with", {ticket: (1.0, 4.0, 1.5) for ticket in tickets})

        with pytest.raises(ValueError, match=r"\S"):
            getattr(self.a_trial(), method)(self.without_addition(), with_addition)
