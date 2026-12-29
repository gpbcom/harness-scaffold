from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import pytest

from tests.e2e.benchmark.catalog.criterion import Criterion
from tests.e2e.benchmark.page.page import ResultPage
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.row import ScoredCriterion
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.layout.documentation.benchmark.result.result import HeadToHeadResult


class TestHeadToHeadResult:
    def _committed(self) -> HeadToHeadResult:
        return HeadToHeadResult(Path(__file__).resolve().parents[5] / "docs" / "head-to-head" / "result.md")

    def _versions(self) -> Dict[str, str]:
        return {"bmad": "6.0.0", "openspec": "1.2.3", "harness-scaffold": "1.0.0"}

    def _row(self, criterion_id: str, title: str, values: Dict[str, Optional[float]]) -> ScoredCriterion:
        criterion = Criterion(
            id=criterion_id,
            title=title,
            measure=criterion_id,
            better="lower",
            next_step="Build it.",
            nobody_wins=False,
        )
        return ScoredCriterion(criterion=criterion, values=values, ranks={}, winner=None)

    def _spreads(self) -> List[MeasureSpread]:
        return [
            MeasureSpread("bmad", "new", "tokens", 12.0, 11.0, 13.0, 3),
            MeasureSpread("harness-scaffold", "existing", "time-s", 9.5, 9.25, 10.75, 5),
        ]

    def _text(self) -> str:
        rows = [
            self._row("tokens", "Tokens used", {"bmad": 12.0, "openspec": None, "harness-scaffold": 9.5}),
            self._row("time-s", "Elapsed time", {"bmad": 30.0, "openspec": 41.25, "harness-scaffold": 7.0}),
        ]
        matrix = ScoreMatrix(rows=rows, gaps=[], versions=self._versions(), usage={}, tracked=[])
        return ResultPage().render(matrix, self._spreads(), [], "full")

    def _page(self, folder: Path, text: str) -> Path:
        page = folder / "result.md"
        page.write_text(text, encoding="utf-8")
        return page

    def _without(self, line: str) -> str:
        lines = self._text().splitlines()
        assert line in lines
        return "\n".join(kept for kept in lines if kept != line) + "\n"

    def test_the_committed_result_is_a_stand_in_run_still_pending(self) -> None:
        result = self._committed()
        assert result.mode == "stand-in"
        assert result.pending()

    def test_the_committed_result_names_the_three_contenders_in_order(self) -> None:
        result = self._committed()
        assert list(result.versions) == ["bmad", "openspec", "harness-scaffold"]
        assert result.contenders() == ["bmad", "openspec", "harness-scaffold"]

    def test_the_committed_result_keeps_the_cells_and_the_titles_as_written(self) -> None:
        result = self._committed()
        assert result.cell("tokens", "bmad") == HeadToHeadResult.NOT_MEASURED == "not measured"
        assert result.titles["time-s"] == "Elapsed time"

    def test_a_full_run_is_not_pending(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, self._text())
        result = HeadToHeadResult(page)
        assert result.path == page
        assert result.mode == HeadToHeadResult.MEASURED_MODE == "full"
        assert not result.pending()

    @pytest.mark.parametrize(
        ("criterion", "contender", "text"),
        [
            ("tokens", "bmad", "12.00"),
            ("tokens", "openspec", "not measured"),
            ("tokens", "harness-scaffold", "9.50"),
            ("time-s", "openspec", "41.25"),
        ],
    )
    def test_a_full_run_reads_back_its_values(self, tmp_path: Path, criterion: str, contender: str, text: str) -> None:
        result = HeadToHeadResult(self._page(tmp_path, self._text()))
        assert result.cell(criterion, contender) == text
        assert result.values[criterion][contender] == text

    def test_a_full_run_reads_back_its_versions_and_titles(self, tmp_path: Path) -> None:
        result = HeadToHeadResult(self._page(tmp_path, self._text()))
        assert list(result.versions.items()) == list(self._versions().items())
        assert result.contenders() == ["bmad", "openspec", "harness-scaffold"]
        assert result.titles == {"tokens": "Tokens used", "time-s": "Elapsed time"}

    def test_a_full_run_reads_back_its_spread_rows_in_order(self, tmp_path: Path) -> None:
        result = HeadToHeadResult(self._page(tmp_path, self._text()))
        assert result.spreads == [
            ("bmad", "new", "tokens", "12.0", "11.0", "13.0", "3"),
            ("harness-scaffold", "existing", "time-s", "9.5", "9.25", "10.75", "5"),
        ]

    @pytest.mark.parametrize(
        ("criterion", "contender"),
        [("approval-gates", "bmad"), ("tokens", "kiro"), ("tokens", "Title"), ("tokens", "Winner")],
    )
    def test_an_absent_row_or_column_gives_no_cell(self, tmp_path: Path, criterion: str, contender: str) -> None:
        result = HeadToHeadResult(self._page(tmp_path, self._text()))
        assert result.cell(criterion, contender) is None

    @pytest.mark.parametrize("heading", ResultPage.SECTIONS)
    def test_a_page_missing_a_section_is_refused(self, tmp_path: Path, heading: str) -> None:
        page = self._page(tmp_path, self._without(heading))
        with pytest.raises(ValueError, match=r"."):
            HeadToHeadResult(page)

    def test_a_page_missing_its_mode_line_is_refused(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, self._without("Mode: full."))
        with pytest.raises(ValueError, match=r"."):
            HeadToHeadResult(page)
