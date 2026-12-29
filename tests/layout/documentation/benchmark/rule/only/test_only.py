from __future__ import annotations

# Standard library imports
from datetime import date

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.rule.only.only import OnlyClaim


class TestOnlyClaim:
    def _contender(self, identifier: str) -> Contender:
        return Contender(
            id=identifier,
            name=identifier,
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

    def _benchmark(self) -> Benchmark:
        criteria = [
            Criterion(id="spec-ids", title="Specifications with IDs", group="flow", head_to_head=None),
            Criterion(id="approval-gates", title="Approval gates", group="flow", head_to_head=None),
            Criterion(id="tokens", title="Tokens used", group="flow", head_to_head="tokens"),
            Criterion(id="checks", title="Checks", group="flow", head_to_head=None),
            Criterion(id="wording-checks", title="Checks of wording", group="flow", head_to_head=None),
        ]
        scores = {
            "spec-ids": ("✅", "🟡"),
            "approval-gates": ("✅", "✅"),
            "tokens": ("✅", "❌"),
            "checks": ("✅", "✅"),
            "wording-checks": ("✅", "❌"),
        }
        cells = []
        for criterion, (engine, other) in scores.items():
            cells.append(self._cell("harness-scaffold", criterion, engine))
            cells.append(self._cell("bmad", criterion, other))
        return Benchmark(
            date=date(2026, 12, 1),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "groups"],
            groups={"flow": "Flow"},
            criteria=criteria,
            contenders=[self._contender("harness-scaffold"), self._contender("bmad")],
            cells=cells,
            coming_next=[],
        )

    @pytest.mark.parametrize(
        "line",
        [
            "It is the only tool read that Specifications with IDs.",
            "It is the only tool read that spec-ids.",
            "IT IS THE ONLY TOOL READ THAT SPECIFICATIONS WITH IDS.",
            "It is the only tool read that Checks of wording.",
            "It is the only tool read about Approval gates.",
        ],
    )
    def test_a_claim_on_a_row_topped_by_one_contender_passes(self, line: str) -> None:
        assert OnlyClaim().shared(line, self._benchmark()) == []

    @pytest.mark.parametrize(
        "line",
        [
            "It is the only tool read that Approval gates.",
            "It is The Only Tool Read That APPROVAL-GATES.",
            "It is the only tool read that Tokens used.",
            "It is the only tool read that does everything.",
        ],
    )
    def test_a_claim_no_sole_unmeasured_top_supports_is_reported(self, line: str) -> None:
        assert OnlyClaim().shared(line, self._benchmark()) == ["line 1"]

    def test_each_reported_claim_gives_its_line_number(self) -> None:
        text = (
            "Intro.\n\n"
            "It is the only tool read that Approval gates.\n"
            "It is the only tool read that Specifications with IDs.\n"
            "It is the only tool read that Tokens used.\n"
        )
        assert OnlyClaim().shared(text, self._benchmark()) == ["line 3", "line 5"]
