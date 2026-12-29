from __future__ import annotations

# Standard library imports
from datetime import date
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.data.section.need import Need
from tests.layout.documentation.benchmark.data.source import Source
from tests.layout.documentation.benchmark.render.fit.fit import FitLines
from tests.layout.documentation.benchmark.rule.fit.fit import BetterFit


class TestFitLines:
    def _contender(self, identifier: str, name: str, urls: List[str]) -> Contender:
        return Contender(
            id=identifier,
            name=name,
            maker="maker",
            version="1.0",
            summary="summary",
            scored=True,
            sources=[Source(url=url, read=date(2026, 11, 3), vendor=False) for url in urls],
        )

    def _benchmark(self, needs: List[Need], scores: Dict[str, Dict[str, str]]) -> Benchmark:
        titles = {"spec-ids": "Specifications with IDs", "gates": "Approval gates", "tokens": "Tokens used"}
        criteria = [
            Criterion(
                id=identifier,
                title=titles[identifier],
                group="flow",
                head_to_head="tokens" if identifier == "tokens" else None,
            )
            for identifier in scores
        ]
        cells = [
            Cell(
                contender=contender,
                criterion=criterion,
                score=score,
                words="words",
                sources=[],
                evidence=None,
                judgement=False,
                value=None,
            )
            for criterion, row in scores.items()
            for contender, score in row.items()
        ]
        return Benchmark(
            date=date(2026, 12, 1),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "groups"],
            groups={"flow": "Flow"},
            criteria=criteria,
            contenders=[
                self._contender("harness-scaffold", "Harness-Scaffold", []),
                self._contender("bmad", "BMAD Method", ["https://example.com/bmad"]),
                self._contender("openspec", "OpenSpec", ["https://example.com/openspec"]),
                self._contender("kiro", "Kiro", ["https://example.com/kiro"]),
                self._contender("aider", "Aider", []),
            ],
            cells=cells,
            coming_next=[],
            needs=needs,
        )

    def _need(self, title: str, tools: List[str], why: str, criteria: List[str]) -> Need:
        return Need(
            id=title.lower().replace(" ", "-"),
            need=title,
            tools=tools,
            why=why,
            criteria=criteria,
            weak_point=False,
            sources=[],
        )

    @pytest.mark.parametrize(
        ("tools", "expected"),
        [
            (["kiro"], "[Kiro](https://example.com/kiro)"),
            (["kiro", "bmad"], "[Kiro](https://example.com/kiro) or [BMAD Method](https://example.com/bmad)"),
            (
                ["aider", "kiro", "bmad"],
                "Aider, [Kiro](https://example.com/kiro) or [BMAD Method](https://example.com/bmad)",
            ),
        ],
    )
    def test_a_need_with_no_criteria_names_its_tools_and_no_row(self, tools: List[str], expected: str) -> None:
        benchmark = self._benchmark([self._need("A small change", tools, "for a light flow", [])], {})
        assert FitLines().bullets(benchmark) == f"- **A small change.** Choose {expected} for a light flow."

    def test_the_contenders_above_the_engine_follow_the_tools_in_contender_order(self) -> None:
        benchmark = self._benchmark(
            [self._need("Traceability", ["kiro"], "for its specifications", ["gates", "spec-ids"])],
            {
                "spec-ids": {"harness-scaffold": "🟡", "bmad": "✅", "openspec": "❌", "kiro": "✅"},
                "gates": {"harness-scaffold": "🟡", "bmad": "❌", "openspec": "🔌", "kiro": "❌"},
            },
        )
        assert FitLines().bullets(benchmark) == (
            "- **Traceability.** Choose [Kiro](https://example.com/kiro), "
            "[BMAD Method](https://example.com/bmad) or [OpenSpec](https://example.com/openspec) "
            "for its specifications. Rows: Approval gates, Specifications with IDs."
        )

    def test_one_line_is_written_per_need_in_file_order(self) -> None:
        benchmark = self._benchmark(
            [
                self._need("Second in name", ["openspec"], "first in the file", []),
                self._need("First in name", ["bmad"], "second in the file", []),
            ],
            {},
        )
        assert FitLines().bullets(benchmark) == (
            "- **Second in name.** Choose [OpenSpec](https://example.com/openspec) first in the file.\n"
            "- **First in name.** Choose [BMAD Method](https://example.com/bmad) second in the file."
        )

    @pytest.mark.parametrize("why", ["for a light flow", "for a light flow."])
    def test_a_why_ends_with_one_full_stop(self, why: str) -> None:
        benchmark = self._benchmark([self._need("A small change", ["kiro"], why, [])], {})
        assert FitLines().bullets(benchmark) == (
            "- **A small change.** Choose [Kiro](https://example.com/kiro) for a light flow."
        )

    def test_no_need_gives_a_sentence(self) -> None:
        assert FitLines().bullets(self._benchmark([], {})) == "No other tool fits better on a row compared."

    def test_the_lines_cover_every_row_a_contender_tops_the_engine_on(self) -> None:
        benchmark = self._benchmark(
            [
                self._need("Traceability", ["kiro"], "for its specifications", ["spec-ids"]),
                self._need("Control", ["bmad"], "for its gates", ["gates"]),
            ],
            {
                "spec-ids": {"harness-scaffold": "❌", "bmad": "✅", "openspec": "🟡", "aider": "🔌"},
                "gates": {"harness-scaffold": "🟡", "openspec": "✅"},
                "tokens": {"harness-scaffold": "❌", "bmad": "✅"},
            },
        )
        assert BetterFit().uncovered(FitLines().bullets(benchmark), benchmark) == []
