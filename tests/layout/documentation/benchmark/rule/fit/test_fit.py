from __future__ import annotations

# Standard library imports
from datetime import date
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.rule.fit.fit import BetterFit


class TestBetterFit:
    def _contender(self, identifier: str, name: str) -> Contender:
        return Contender(
            id=identifier,
            name=name,
            maker="maker",
            version="1.0",
            summary="summary",
            scored=True,
            sources=[],
        )

    def _cell(self, contender: str, criterion: str, score: str) -> Cell:
        return Cell(
            contender=contender,
            criterion=criterion,
            score=score,
            words="words",
            sources=[],
            evidence=None,
            judgement=False,
            value=None,
        )

    def _benchmark(self, rows: List[Tuple[str, str, Optional[str], str, str]]) -> Benchmark:
        criteria: List[Criterion] = []
        cells: List[Cell] = []
        for identifier, title, engine, bmad, openspec in rows:
            head_to_head = "tokens" if identifier == "tokens" else None
            criteria.append(Criterion(id=identifier, title=title, group="flow", head_to_head=head_to_head))
            if engine is not None:
                cells.append(self._cell("harness-scaffold", identifier, engine))
            cells.append(self._cell("bmad", identifier, bmad))
            cells.append(self._cell("openspec", identifier, openspec))
        return Benchmark(
            date=date(2026, 12, 1),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "groups"],
            groups={"flow": "Flow"},
            criteria=criteria,
            contenders=[
                self._contender("harness-scaffold", "Harness-Scaffold"),
                self._contender("bmad", "BMAD Method"),
                self._contender("openspec", "OpenSpec"),
            ],
            cells=cells,
            coming_next=[],
        )

    def _one_row(self) -> Benchmark:
        return self._benchmark([("spec-ids", "Specifications with IDs", "🟡", "✅", "✅")])

    @pytest.mark.parametrize(
        "section",
        [
            "- Specifications with IDs: BMAD Method and OpenSpec ([docs](https://example.com/a)).",
            "- specifications WITH ids: BMAD Method and OpenSpec ([docs](http://example.com/a)).",
            "- spec-ids: BMAD Method and OpenSpec ([docs](https://example.com/a)).",
        ],
    )
    def test_a_bullet_naming_the_row_every_contender_and_a_link_covers_it(self, section: str) -> None:
        assert BetterFit().uncovered(section, self._one_row()) == []

    @pytest.mark.parametrize(
        "section",
        [
            "",
            "- Specifications with IDs: BMAD Method ([docs](https://example.com/a)).",
            "- Specifications with IDs: BMAD Method and OpenSpec.",
            "- Specifications with IDs: BMAD Method and OpenSpec ([docs](../page.md)).",
            "- BMAD Method and OpenSpec ([docs](https://example.com/a)).",
            "Specifications with IDs: BMAD Method and OpenSpec ([docs](https://example.com/a)).",
            "- Specifications with IDs: BMAD Method ([a](https://example.com/a)).\n"
            "- Specifications with IDs: OpenSpec ([b](https://example.com/b)).",
        ],
    )
    def test_a_row_no_single_bullet_covers_is_uncovered(self, section: str) -> None:
        assert BetterFit().uncovered(section, self._one_row()) == ["spec-ids"]

    @pytest.mark.parametrize("engine", [None, "❔", "➖"])
    def test_an_engine_cell_absent_or_not_compared_ranks_below(self, engine: Optional[str]) -> None:
        benchmark = self._benchmark([("spec-ids", "Specifications with IDs", engine, "🟡", "❔")])
        assert BetterFit().uncovered("", benchmark) == ["spec-ids"]

    def test_a_row_the_engine_tops_needs_no_bullet(self) -> None:
        benchmark = self._benchmark([("spec-ids", "Specifications with IDs", "✅", "✅", "❌")])
        assert BetterFit().uncovered("", benchmark) == []

    def test_a_measured_row_is_ignored(self) -> None:
        benchmark = self._benchmark([("tokens", "Tokens used", "❌", "✅", "✅")])
        assert BetterFit().uncovered("", benchmark) == []

    def test_uncovered_rows_follow_the_order_of_the_criteria(self) -> None:
        benchmark = self._benchmark(
            [("spec-ids", "Specifications with IDs", "❌", "✅", "❌"), ("approval-gates", "Gates", "❌", "✅", "❌")]
        )
        assert BetterFit().uncovered("", benchmark) == ["spec-ids", "approval-gates"]

    def test_ten_bullet_lines_are_within_the_limit(self) -> None:
        section = "\n".join(["- Another point."] * 15)
        benchmark = self._benchmark([("spec-ids", "Specifications with IDs", "✅", "✅", "❌")])
        assert BetterFit().uncovered(section, benchmark) == []

    def test_more_than_ten_bullet_lines_are_reported_first(self) -> None:
        section = "\n".join(["- Another point."] * 16)
        assert BetterFit().uncovered(section, self._one_row()) == ["lines 16", "spec-ids"]
