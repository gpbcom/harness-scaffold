from __future__ import annotations

# Standard library imports
from datetime import date
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult
from tests.layout.documentation.benchmark.rule.measure.measure import MeasuredRow


class TestMeasuredRow:
    def _result(self, folder: Path) -> HeadToHeadResult:
        committed = Path(__file__).resolve().parents[6] / "docs" / "head-to-head" / "result.md"
        text = committed.read_text(encoding="utf-8")
        text = text.replace(
            "| tokens | Tokens used | not measured | not measured | not measured | none |",
            "| tokens | Tokens used | 12.00 | not measured | 9.00 | none |",
        )
        path = folder / "result.md"
        path.write_text(text, encoding="utf-8")
        return HeadToHeadResult(path)

    def _criterion(self, identifier: str, head_to_head: Optional[str]) -> Criterion:
        return Criterion(id=identifier, title=identifier, group="measure", head_to_head=head_to_head)

    def _cell(self, contender: str, value: Optional[str], criterion: str = "tokens") -> Cell:
        return Cell(
            contender=contender,
            criterion=criterion,
            score="❔",
            words="words",
            sources=[],
            evidence=None,
            judgement=False,
            value=value,
        )

    def _benchmark(self, criteria: List[Criterion], cells: List[Cell]) -> Benchmark:
        return Benchmark(
            date=date(2026, 12, 1),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "groups"],
            groups={"measure": "Measures"},
            criteria=criteria,
            contenders=[],
            cells=cells,
            coming_next=[],
        )

    @pytest.mark.parametrize("value", [None, "13.00", "not measured"])
    def test_a_missing_or_different_value_is_reported(self, tmp_path: Path, value: Optional[str]) -> None:
        benchmark = self._benchmark([self._criterion("tokens", "tokens")], [self._cell("bmad", value)])
        assert MeasuredRow().differ(benchmark, self._result(tmp_path)) == ["bmad/tokens"]

    def test_equal_values_pass(self, tmp_path: Path) -> None:
        cells = [
            self._cell("bmad", "12.00"),
            self._cell("openspec", "not measured"),
            self._cell("harness-scaffold", "9.00"),
        ]
        benchmark = self._benchmark([self._criterion("tokens", "tokens")], cells)
        assert MeasuredRow().differ(benchmark, self._result(tmp_path)) == []

    def test_the_differing_cells_are_sorted(self, tmp_path: Path) -> None:
        cells = [self._cell("openspec", "1.00"), self._cell("bmad", "1.00")]
        benchmark = self._benchmark([self._criterion("tokens", "tokens")], cells)
        assert MeasuredRow().differ(benchmark, self._result(tmp_path)) == ["bmad/tokens", "openspec/tokens"]

    def test_a_contender_the_result_does_not_run_is_ignored(self, tmp_path: Path) -> None:
        benchmark = self._benchmark([self._criterion("tokens", "tokens")], [self._cell("spec-kit", None)])
        assert MeasuredRow().differ(benchmark, self._result(tmp_path)) == []

    def test_a_criterion_without_a_head_to_head_is_ignored(self, tmp_path: Path) -> None:
        benchmark = self._benchmark([self._criterion("tokens", None)], [self._cell("bmad", "1.00")])
        assert MeasuredRow().differ(benchmark, self._result(tmp_path)) == []

    def test_an_unknown_head_to_head_id_is_reported(self, tmp_path: Path) -> None:
        benchmark = self._benchmark([self._criterion("speed", "no-such-row")], [])
        assert MeasuredRow().differ(benchmark, self._result(tmp_path)) == ["speed unknown"]
