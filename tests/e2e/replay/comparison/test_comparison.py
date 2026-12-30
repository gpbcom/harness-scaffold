from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.benchmark.spread.summary import RunSummary
from tests.e2e.replay.comparison.comparison import ReplayComparison
from tests.e2e.replay.comparison.delta import MeasureDelta


class TestReplayComparison:
    BETTER: ClassVar[Dict[str, str]] = {
        "done-passed": "higher",
        "tokens": "lower",
        "cost-usd": "lower",
        "time-s": "lower",
        "rework-rounds": "lower",
        "review-findings": "lower",
    }
    FLAG_MEASURES: ClassVar[List[str]] = ["done-passed", "review-findings"]

    def comparison(self) -> ReplayComparison:
        return ReplayComparison(self.BETTER, list(self.BETTER), self.FLAG_MEASURES)

    def spread(
        self,
        measure: str,
        median: float,
        ticket: str = "reading",
        contender: str = "current",
        low: float = 10.0,
        high: float = 20.0,
    ) -> MeasureSpread:
        return MeasureSpread(
            contender=contender, sample=ticket, measure=measure, median=median, low=low, high=high, runs=3
        )

    def delta(self, measure: str, worse: bool) -> MeasureDelta:
        return MeasureDelta(
            ticket="reading",
            measure=measure,
            better=self.BETTER[measure],
            current=self.spread(measure, 15.0),
            changed=self.spread(measure, 15.0, contender="changed"),
            worse=worse,
        )

    def measures(self, ticket: str, values: Dict[str, float]) -> ContenderMeasures:
        return ContenderMeasures(contender="current", sample=ticket, version="current", values=values, steps=[])

    def test_the_comparison_keeps_the_directions_and_the_measure_lists(self) -> None:
        comparison = ReplayComparison(self.BETTER, ("tokens", "done-passed"), ("done-passed",))

        assert comparison.better == self.BETTER
        assert comparison.model_measures == ["tokens", "done-passed"]
        assert comparison.flag_measures == ["done-passed"]

    def test_the_spreads_are_those_of_the_head_to_head_summary(self) -> None:
        runs = [
            [
                self.measures("reading", {"tokens": tokens, "done-passed": 1.0, "approval-gates": 2.0}),
                self.measures("archive", {"tokens": tokens * 2, "done-passed": 0.0}),
            ]
            for tokens in (100.0, 300.0, 200.0)
        ]

        spreads = self.comparison().spreads(runs)

        assert spreads == RunSummary(list(self.BETTER)).spreads(runs)
        assert [(spread.sample, spread.measure, spread.median) for spread in spreads] == [
            ("archive", "done-passed", 0.0),
            ("archive", "tokens", 400.0),
            ("reading", "done-passed", 1.0),
            ("reading", "tokens", 200.0),
        ]

    @pytest.mark.parametrize(
        "tickets",
        [[], [["reading"], ["archive"]], [["reading", "archive"], ["reading"]]],
        ids=["no-run", "another-ticket", "a-missing-ticket"],
    )
    def test_runs_that_cannot_be_summarised_are_refused(self, tickets: List[List[str]]) -> None:
        runs = [[self.measures(ticket, {"tokens": 1.0}) for ticket in run] for run in tickets]

        with pytest.raises(ValueError, match=r"\S"):
            self.comparison().spreads(runs)

    def test_each_ticket_and_measure_gets_one_delta_sorted_by_ticket_then_measure(self) -> None:
        pairs = [("reading", "tokens"), ("archive", "tokens"), ("reading", "done-passed"), ("archive", "time-s")]
        current = [self.spread(measure, 15.0, ticket=ticket, contender="baseline") for ticket, measure in pairs]
        changed = [
            self.spread(measure, 15.0, ticket=ticket, contender="changed") for ticket, measure in reversed(pairs)
        ]

        deltas = self.comparison().compare(current, changed)

        assert deltas == [
            MeasureDelta(
                ticket=ticket,
                measure=measure,
                better=self.BETTER[measure],
                current=self.spread(measure, 15.0, ticket=ticket, contender="baseline"),
                changed=self.spread(measure, 15.0, ticket=ticket, contender="changed"),
                worse=False,
            )
            for ticket, measure in [
                ("archive", "time-s"),
                ("archive", "tokens"),
                ("reading", "done-passed"),
                ("reading", "tokens"),
            ]
        ]

    def test_a_delta_says_whether_the_changed_version_is_worse(self) -> None:
        current = [self.spread("done-passed", 15.0), self.spread("tokens", 15.0)]
        changed = [self.spread("done-passed", 9.0), self.spread("tokens", 9.0)]

        deltas = self.comparison().compare(current, changed)

        assert [(delta.measure, delta.better, delta.worse) for delta in deltas] == [
            ("done-passed", "higher", True),
            ("tokens", "lower", False),
        ]

    def test_a_measure_without_a_direction_gets_no_delta(self) -> None:
        current = [self.spread("approval-gates", 15.0), self.spread("tokens", 15.0)]
        changed = [self.spread("approval-gates", 99.0), self.spread("tokens", 15.0)]

        deltas = self.comparison().compare(current, changed)

        assert [delta.measure for delta in deltas] == ["tokens"]

    @pytest.mark.parametrize(
        ("current_pairs", "changed_pairs"),
        [
            ([("reading", "tokens"), ("reading", "time-s")], [("reading", "tokens")]),
            ([("reading", "tokens")], [("reading", "tokens"), ("reading", "time-s")]),
            ([("reading", "tokens")], [("archive", "tokens")]),
            ([("reading", "tokens")], [("reading", "time-s")]),
            ([("reading", "tokens")], []),
        ],
        ids=["measure-missing", "measure-added", "another-ticket", "another-measure", "nothing-changed"],
    )
    def test_two_sides_with_different_pairs_are_refused(
        self, current_pairs: List[Tuple[str, str]], changed_pairs: List[Tuple[str, str]]
    ) -> None:
        current = [self.spread(measure, 15.0, ticket=ticket) for ticket, measure in current_pairs]
        changed = [self.spread(measure, 15.0, ticket=ticket) for ticket, measure in changed_pairs]

        with pytest.raises(ValueError, match=r"\S"):
            self.comparison().compare(current, changed)

    @pytest.mark.parametrize(
        ("better", "median", "expected"),
        [
            ("lower", 21.0, True),
            ("lower", 20.0, False),
            ("lower", 15.0, False),
            ("lower", 10.0, False),
            ("lower", 5.0, False),
            ("higher", 9.0, True),
            ("higher", 10.0, False),
            ("higher", 15.0, False),
            ("higher", 20.0, False),
            ("higher", 25.0, False),
        ],
    )
    def test_a_median_is_worse_only_outside_the_current_spread_on_the_worse_side(
        self, better: str, median: float, expected: bool
    ) -> None:
        current = self.spread("tokens", 15.0, low=10.0, high=20.0)
        changed = self.spread("tokens", median, contender="changed", low=0.0, high=30.0)

        assert self.comparison().worse(better, current, changed) is expected

    @pytest.mark.parametrize("better", ["", "smaller", "Lower"])
    def test_an_unknown_direction_is_refused(self, better: str) -> None:
        with pytest.raises(ValueError, match=r"\S"):
            self.comparison().worse(better, self.spread("tokens", 15.0), self.spread("tokens", 25.0))

    @pytest.mark.parametrize(
        ("worse", "expected"),
        [
            (["done-passed"], True),
            (["review-findings"], True),
            (["done-passed", "review-findings"], True),
            (["tokens", "review-findings"], True),
            (["tokens"], False),
            (["cost-usd"], False),
            (["time-s"], False),
            (["tokens", "cost-usd", "time-s"], False),
            ([], False),
        ],
        ids=lambda value: "+".join(value) or "nothing" if isinstance(value, list) else str(value),
    )
    def test_the_change_is_flagged_only_when_a_flag_measure_is_worse(self, worse: List[str], expected: bool) -> None:
        deltas = [self.delta(measure, measure in worse) for measure in self.BETTER]

        assert self.comparison().flagged(deltas) is expected
