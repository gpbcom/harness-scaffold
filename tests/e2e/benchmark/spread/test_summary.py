from __future__ import annotations

from typing import Dict, List

import pytest

from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.benchmark.spread.summary import RunSummary
from tests.e2e.benchmark.step.result import MeasuredStep


class TestRunSummary:
    def measures(
        self,
        values: Dict[str, float],
        contender: str = "bmad",
        sample: str = "new",
        version: str = "1.0.0",
        output: str = "done",
    ) -> ContenderMeasures:
        step = MeasuredStep(
            contender=contender,
            sample=sample,
            step="plan",
            exit_code=0,
            time_s=1.0,
            input_tokens=10,
            output_tokens=5,
            cost_usd=0.5,
            interventions=0,
            output=output,
        )
        return ContenderMeasures(contender=contender, sample=sample, version=version, values=values, steps=[step])

    def three_runs(self) -> List[List[ContenderMeasures]]:
        return [[self.measures({"tokens": tokens})] for tokens in (100.0, 300.0, 200.0)]

    def test_three_runs_give_the_median_the_low_the_high_and_the_run_count(self) -> None:
        spreads = RunSummary(["tokens"]).spreads(self.three_runs())

        assert spreads == [
            MeasureSpread(contender="bmad", sample="new", measure="tokens", median=200.0, low=100.0, high=300.0, runs=3)
        ]

    def test_the_spreads_are_sorted_and_only_model_measures_get_one(self) -> None:
        run = [
            self.measures({"tokens": 4.0, "time_s": 2.0, "approval-gates": 1.0}, contender="openspec"),
            self.measures({"tokens": 3.0, "time_s": 1.0}, contender="bmad", sample="new"),
            self.measures({"time_s": 5.0, "defects": 2.0}, contender="bmad", sample="existing"),
        ]

        spreads = RunSummary(["tokens", "time_s", "person-minutes"]).spreads([run, run])

        assert [(spread.contender, spread.sample, spread.measure) for spread in spreads] == [
            ("bmad", "existing", "time_s"),
            ("bmad", "new", "time_s"),
            ("bmad", "new", "tokens"),
            ("openspec", "new", "time_s"),
            ("openspec", "new", "tokens"),
        ]

    def test_the_merged_measures_take_the_medians_and_keep_the_rest_of_the_first_run(self) -> None:
        first = [
            self.measures({"tokens": 100.0, "defects": 1.0}, contender="openspec", output="first"),
            self.measures({"tokens": 10.0, "defects": 3.0}, sample="existing", output="first"),
        ]
        second = [
            self.measures({"tokens": 30.0, "defects": 4.0}, sample="existing", version="2.0.0", output="second"),
            self.measures({"tokens": 300.0, "defects": 2.0}, contender="openspec", version="2.0.0"),
        ]
        third = [
            self.measures({"tokens": 200.0, "defects": 2.0}, contender="openspec", version="3.0.0"),
            self.measures({"tokens": 20.0, "defects": 5.0}, sample="existing", version="3.0.0"),
        ]

        merged = RunSummary(["tokens"]).merged([first, second, third])

        assert merged == [
            self.measures({"tokens": 200.0, "defects": 1.0}, contender="openspec", output="first"),
            self.measures({"tokens": 20.0, "defects": 3.0}, sample="existing", output="first"),
        ]

    def test_nothing_is_unstable_when_the_deterministic_values_match(self) -> None:
        first = [
            self.measures({"tokens": 100.0, "approval-gates": 2.0}),
            self.measures({"tokens": 50.0, "approval-gates": 1.0}, contender="openspec"),
        ]
        second = [
            self.measures({"tokens": 90.0, "approval-gates": 1.0}, contender="openspec", output="other"),
            self.measures({"tokens": 300.0, "approval-gates": 2.0}, output="other"),
        ]

        assert RunSummary(["tokens"]).unstable([first, second]) == []

    def test_a_check_that_differs_between_runs_is_named_as_unstable(self) -> None:
        first = [
            self.measures({"tokens": 1.0, "file-ownership": 1.0, "approval-gates": 1.0}, contender="openspec"),
            self.measures({"tokens": 1.0, "file-ownership": 1.0, "approval-gates": 1.0}),
        ]
        second = [
            self.measures({"tokens": 2.0, "file-ownership": 0.0, "approval-gates": 1.0}, contender="openspec"),
            self.measures({"tokens": 2.0, "file-ownership": 1.0, "approval-gates": 0.0}),
        ]

        unstable = RunSummary(["tokens"]).unstable([first, first, second])

        assert unstable == ["bmad/new/approval-gates", "openspec/new/file-ownership"]

    def test_a_version_that_differs_between_runs_is_named_as_unstable(self) -> None:
        first = [self.measures({"approval-gates": 1.0})]
        second = [self.measures({"approval-gates": 1.0}, version="2.0.0")]

        assert RunSummary([]).unstable([first, second]) == ["bmad/new/version"]

    @pytest.mark.parametrize("method", ["spreads", "merged", "unstable"])
    def test_no_runs_are_refused(self, method: str) -> None:
        with pytest.raises(ValueError, match=r"\S"):
            getattr(RunSummary(["tokens"]), method)([])

    @pytest.mark.parametrize("method", ["spreads", "merged", "unstable"])
    @pytest.mark.parametrize(
        ("contender", "sample"),
        [("openspec", "new"), ("bmad", "existing")],
    )
    def test_runs_with_different_pairs_are_refused(self, method: str, contender: str, sample: str) -> None:
        first = [self.measures({"tokens": 1.0})]
        second = [self.measures({"tokens": 1.0}, contender=contender, sample=sample)]

        with pytest.raises(ValueError, match=r"\S"):
            getattr(RunSummary(["tokens"]), method)([first, second])
