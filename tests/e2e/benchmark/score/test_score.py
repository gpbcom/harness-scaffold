from __future__ import annotations

from typing import Dict, List, Optional

import pytest

from tests.e2e.benchmark.catalog.criterion import Criterion
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.score.gap import CriterionGap
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.score import HeadToHeadScore
from tests.e2e.benchmark.step.result import MeasuredStep


class TestHeadToHeadScore:
    def criterion(self, measure: str = "approval-gates", better: str = "higher") -> Criterion:
        return Criterion(
            id=measure,
            title=f"The {measure} criterion",
            measure=measure,
            better=better,
            next_step=f"Improve {measure}.",
            nobody_wins=False,
        )

    def step(self, contender: str, sample: str, input_tokens: int, output_tokens: int, cost: float) -> MeasuredStep:
        return MeasuredStep(
            contender=contender,
            sample=sample,
            step="plan",
            exit_code=0,
            time_s=1.0,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost,
            interventions=0,
            output="done",
        )

    def measures(
        self,
        contender: str,
        values: Dict[str, float],
        sample: str = "new",
        version: str = "1.0.0",
        steps: Optional[List[MeasuredStep]] = None,
    ) -> ContenderMeasures:
        return ContenderMeasures(
            contender=contender, sample=sample, version=version, values=values, steps=steps if steps else []
        )

    def one_value_each(self, measure: str, bmad: float, openspec: float, subject: float) -> List[ContenderMeasures]:
        return [
            self.measures("bmad", {measure: bmad}),
            self.measures("openspec", {measure: openspec}),
            self.measures("harness-scaffold", {measure: subject}),
        ]

    def score(self, criteria: List[Criterion], measures: List[ContenderMeasures]) -> ScoreMatrix:
        contenders = ["bmad", "openspec", "harness-scaffold"]
        return HeadToHeadScore(criteria, contenders, ["community", "maturity"]).score(measures)

    def test_a_strict_win_on_a_higher_is_better_check_names_the_winner_and_leaves_no_gap(self) -> None:
        criterion = self.criterion()

        matrix = self.score([criterion], self.one_value_each("approval-gates", 1.0, 2.0, 3.0))

        assert matrix.rows[0].criterion == criterion
        assert matrix.rows[0].winner == "harness-scaffold"
        assert matrix.rows[0].ranks == {"harness-scaffold": 1, "openspec": 2, "bmad": 3}
        assert matrix.gaps == []

    def test_the_smallest_value_wins_a_lower_is_better_measure(self) -> None:
        matrix = self.score([self.criterion("defects", "lower")], self.one_value_each("defects", 5.0, 3.0, 1.0))

        assert matrix.rows[0].winner == "harness-scaffold"
        assert matrix.rows[0].ranks == {"harness-scaffold": 1, "openspec": 2, "bmad": 3}
        assert matrix.gaps == []

    def test_a_tie_for_best_has_no_winner_and_is_a_gap(self) -> None:
        matrix = self.score([self.criterion()], self.one_value_each("approval-gates", 3.0, 1.0, 3.0))

        assert matrix.rows[0].winner is None
        assert matrix.gaps == [
            CriterionGap(criterion_id="approval-gates", reason="tie", next_step="Improve approval-gates.")
        ]

    @pytest.mark.parametrize(
        ("better", "bmad", "openspec", "subject", "winner"),
        [
            ("higher", 3.0, 1.0, 2.0, "bmad"),
            ("lower", 3.0, 1.0, 2.0, "openspec"),
            ("higher", 3.0, 3.0, 2.0, None),
        ],
    )
    def test_a_loss_is_a_gap(
        self, better: str, bmad: float, openspec: float, subject: float, winner: Optional[str]
    ) -> None:
        criterion = self.criterion("defects", better)

        matrix = self.score([criterion], self.one_value_each("defects", bmad, openspec, subject))

        assert matrix.rows[0].winner == winner
        assert matrix.gaps == [CriterionGap(criterion_id="defects", reason="loss", next_step="Improve defects.")]

    @pytest.mark.parametrize("other_values", [None, {}, {"defects": 1.0}])
    def test_a_contender_without_the_measure_has_no_value_nor_rank_and_leaves_a_gap(
        self, other_values: Optional[Dict[str, float]]
    ) -> None:
        measures = [
            self.measures("bmad", {"approval-gates": 1.0}),
            self.measures("harness-scaffold", {"approval-gates": 3.0}),
        ]
        if other_values is not None:
            measures.append(self.measures("openspec", other_values))

        matrix = self.score([self.criterion()], measures)

        assert matrix.rows[0].values == {"bmad": 1.0, "openspec": None, "harness-scaffold": 3.0}
        assert matrix.rows[0].ranks == {"harness-scaffold": 1, "bmad": 2}
        assert matrix.rows[0].winner is None
        assert matrix.gaps == [
            CriterionGap(criterion_id="approval-gates", reason="not-measured", next_step="Improve approval-gates.")
        ]

    def test_values_are_summed_over_the_samples_and_tied_contenders_share_a_dense_rank(self) -> None:
        measures = [
            self.measures("bmad", {"approval-gates": 1.0}),
            self.measures("bmad", {"approval-gates": 4.0}, sample="existing"),
            self.measures("openspec", {"approval-gates": 2.0}),
            self.measures("openspec", {"approval-gates": 1.0}, sample="existing"),
            self.measures("harness-scaffold", {"approval-gates": 3.0}),
            self.measures("harness-scaffold", {"approval-gates": 2.0}, sample="existing"),
        ]

        row = self.score([self.criterion()], measures).rows[0]

        assert row.values == {"bmad": 5.0, "openspec": 3.0, "harness-scaffold": 5.0}
        assert row.ranks == {"bmad": 1, "harness-scaffold": 1, "openspec": 2}

    def test_rows_and_gaps_follow_the_order_of_the_criteria(self) -> None:
        criteria = [self.criterion("terminology-drift"), self.criterion("approval-gates"), self.criterion("defects")]
        values = {"terminology-drift": 1.0, "approval-gates": 1.0, "defects": 1.0}
        measures = [self.measures(name, values) for name in ("bmad", "openspec", "harness-scaffold")]

        matrix = self.score(criteria, measures)

        assert [row.criterion for row in matrix.rows] == criteria
        assert [gap.criterion_id for gap in matrix.gaps] == ["terminology-drift", "approval-gates", "defects"]

    def test_tracked_items_are_copied_into_the_matrix_and_are_never_a_row(self) -> None:
        values = {"approval-gates": 1.0, "community": 9.0, "maturity": 9.0}
        measures = [self.measures(name, values) for name in ("bmad", "openspec", "harness-scaffold")]

        matrix = self.score([self.criterion()], measures)

        assert matrix.tracked == ["community", "maturity"]
        assert [row.criterion.id for row in matrix.rows] == ["approval-gates"]

    def test_the_versions_are_those_of_the_measured_contenders(self) -> None:
        measures = [
            self.measures("bmad", {}, version="6.2.0"),
            self.measures("bmad", {}, sample="existing", version="6.3.0"),
            self.measures("harness-scaffold", {}, version="1.0.0"),
        ]

        assert self.score([self.criterion()], measures).versions == {"bmad": "6.2.0", "harness-scaffold": "1.0.0"}

    def test_the_usage_sums_the_tokens_and_the_cost_of_every_step_of_every_sample(self) -> None:
        measures = [
            self.measures(
                "bmad",
                {},
                steps=[self.step("bmad", "new", 100, 10, 0.5), self.step("bmad", "new", 200, 20, 0.25)],
            ),
            self.measures("bmad", {}, sample="existing", steps=[self.step("bmad", "existing", 300, 30, 1.0)]),
            self.measures("openspec", {}, steps=[self.step("openspec", "new", 7, 3, 0.125)]),
            self.measures("harness-scaffold", {}, steps=[self.step("harness-scaffold", "new", 1, 2, 2.0)]),
        ]

        usage = self.score([self.criterion()], measures).usage

        assert usage == {"bmad": (660, 1.75), "openspec": (10, 0.125), "harness-scaffold": (3, 2.0)}

    def test_scoring_the_same_measures_twice_gives_equal_matrices(self) -> None:
        criteria = [self.criterion(), self.criterion("defects", "lower")]
        measures = [
            self.measures("bmad", {"approval-gates": 1.0, "defects": 2.0}),
            self.measures("openspec", {"approval-gates": 2.0}),
            self.measures("harness-scaffold", {"approval-gates": 2.0, "defects": 1.0}),
        ]

        assert self.score(criteria, measures) == self.score(criteria, measures)
