from __future__ import annotations

import datetime
from typing import Dict, List, Optional

import pytest

from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.data.cell import Cell
from tests.layout.documentation.benchmark.data.contender import Contender
from tests.layout.documentation.benchmark.data.criterion import Criterion
from tests.layout.documentation.benchmark.rule.order.order import ScoreOrder


class TestScoreOrder:
    def _a_benchmark(self, scores: Dict[str, str], unscored: Optional[List[str]] = None) -> Benchmark:
        hidden = unscored or []
        ids = ["bmad", "harness-scaffold", "openspec", "kiro"]
        return Benchmark(
            date=datetime.date(2026, 12, 29),
            engine_version="1.0.0",
            engine="harness-scaffold",
            key_figures=["contenders", "criteria", "groups"],
            groups={"planning": "Planning"},
            criteria=[Criterion(id="plans", title="Plans the work", group="planning", head_to_head=None)],
            contenders=[
                Contender(
                    id=name,
                    name=name,
                    maker="Someone",
                    version="1.0",
                    summary="A tool.",
                    scored=name not in hidden,
                    sources=[],
                )
                for name in ids
            ],
            cells=[
                Cell(
                    contender=name,
                    criterion="plans",
                    score=score,
                    words="Words.",
                    sources=[],
                    evidence=None,
                    judgement=False,
                    value=None,
                )
                for name, score in scores.items()
            ],
            coming_next=[],
        )

    def test_the_symbols_are_those_of_the_order_then_those_not_compared(self) -> None:
        assert ScoreOrder.ORDER == ("✅", "🔌", "🟡", "❌")
        assert ScoreOrder.NOT_COMPARED == ("❔", "➖")
        assert ScoreOrder.SCORES == ("✅", "🔌", "🟡", "❌", "❔", "➖")

    @pytest.mark.parametrize(
        ("score", "rank"), [("✅", 0), ("🔌", 1), ("🟡", 2), ("❌", 3), ("❔", None), ("➖", None), (None, None)]
    )
    def test_a_score_is_ranked_best_first_and_an_uncompared_one_is_not(
        self, score: Optional[str], rank: Optional[int]
    ) -> None:
        assert ScoreOrder().rank(score) == rank

    @pytest.mark.parametrize("score", ["yes", "✔", ""])
    def test_an_unknown_symbol_is_refused(self, score: str) -> None:
        with pytest.raises(ValueError, match=r"\S"):
            ScoreOrder().rank(score)

    @pytest.mark.parametrize(
        ("scores", "top"),
        [
            ({"bmad": "🟡", "harness-scaffold": "✅", "openspec": "🔌"}, ["harness-scaffold"]),
            (
                {"bmad": "✅", "harness-scaffold": "✅", "openspec": "❌", "kiro": "✅"},
                ["bmad", "harness-scaffold", "kiro"],
            ),
            ({"bmad": "❌", "harness-scaffold": "❔", "openspec": "➖"}, ["bmad"]),
            ({"bmad": "❔", "harness-scaffold": "➖"}, []),
            ({}, []),
        ],
    )
    def test_the_top_contenders_share_the_best_compared_score(self, scores: Dict[str, str], top: List[str]) -> None:
        assert ScoreOrder().top(self._a_benchmark(scores), "plans") == top

    def test_a_contender_that_is_not_scored_is_never_at_the_top(self) -> None:
        benchmark = self._a_benchmark({"bmad": "✅", "harness-scaffold": "🟡"}, unscored=["bmad"])

        assert ScoreOrder().top(benchmark, "plans") == ["harness-scaffold"]

    @pytest.mark.parametrize(
        ("scores", "above"),
        [
            ({"bmad": "✅", "harness-scaffold": "🟡", "openspec": "🔌", "kiro": "❌"}, ["bmad", "openspec"]),
            ({"bmad": "✅", "harness-scaffold": "✅", "openspec": "🔌"}, []),
            ({"bmad": "❌", "openspec": "❔", "kiro": "➖"}, ["bmad"]),
            ({"bmad": "❌", "harness-scaffold": "❔", "openspec": "🟡"}, ["bmad", "openspec"]),
            ({"bmad": "❌", "harness-scaffold": "➖"}, ["bmad"]),
            ({"harness-scaffold": "❌", "openspec": "❔"}, []),
        ],
    )
    def test_the_contenders_above_the_engine_rank_better_than_it(
        self, scores: Dict[str, str], above: List[str]
    ) -> None:
        assert ScoreOrder().above_engine(self._a_benchmark(scores), "plans") == above

    def test_a_contender_that_is_not_scored_is_never_above_the_engine(self) -> None:
        benchmark = self._a_benchmark({"bmad": "✅", "harness-scaffold": "❌"}, unscored=["bmad"])

        assert ScoreOrder().above_engine(benchmark, "plans") == []
