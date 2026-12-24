from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Union

import pytest
import yaml

from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.measure.minute import PersonMinutes
from tests.e2e.benchmark.step.result import MeasuredStep


class TestPersonMinutes:
    def recorded_file(self, tmp_path: Path, content: Union[Dict[str, Dict[str, float]], List[str]]) -> Path:
        path = tmp_path / "minutes.yaml"
        path.write_text(yaml.safe_dump(content), encoding="utf-8")
        return path

    def test_with_no_recorded_file_the_minutes_are_the_interventions_times_the_rate(self) -> None:
        assert PersonMinutes(2.0).minutes("bmad", "reading", 3) == 6.0

    def test_a_recorded_file_that_names_the_pair_wins(self, tmp_path: Path) -> None:
        path = self.recorded_file(tmp_path, {"bmad": {"reading": 17.5}})
        assert PersonMinutes(2.0, path).minutes("bmad", "reading", 3) == 17.5

    @pytest.mark.parametrize(
        ("contender", "sample"),
        [("openspec", "reading"), ("bmad", "ledger")],
    )
    def test_a_recorded_file_that_does_not_name_the_pair_falls_back_to_the_rate(
        self, tmp_path: Path, contender: str, sample: str
    ) -> None:
        path = self.recorded_file(tmp_path, {"bmad": {"reading": 17.5}})
        assert PersonMinutes(2.0, path).minutes(contender, sample, 3) == 6.0

    @pytest.mark.parametrize(
        ("rate", "content"),
        [
            (-1.0, None),
            (2.0, {"bmad": {"reading": -5.0}}),
            (2.0, ["bmad", "reading"]),
        ],
        ids=["a-negative-rate", "a-negative-recorded-value", "a-recorded-file-that-is-a-list"],
    )
    def test_a_wrong_rate_or_recorded_file_is_refused(
        self,
        tmp_path: Path,
        rate: float,
        content: Optional[Union[Dict[str, Dict[str, float]], List[str]]],
    ) -> None:
        path = None if content is None else self.recorded_file(tmp_path, content)
        with pytest.raises(ValueError, match=r"\S"):
            PersonMinutes(rate, path).minutes("bmad", "reading", 1)

    def test_the_measures_of_a_contender_keep_their_five_fields_in_order(self) -> None:
        step = MeasuredStep("bmad", "reading", "plan", 0, 1.5, 10, 20, 0.25, 1, "done")
        measures = ContenderMeasures("bmad", "reading", "1.0.0", {"tokens": 30.0}, [step])
        assert ContenderMeasures._fields == ("contender", "sample", "version", "values", "steps")
        assert tuple(measures) == ("bmad", "reading", "1.0.0", {"tokens": 30.0}, [step])
