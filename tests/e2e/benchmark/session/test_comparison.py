from __future__ import annotations

from typing import Dict, List, Optional

import pytest

from tests.e2e.benchmark.catalog.criterion import Criterion
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.row import ScoredCriterion
from tests.e2e.benchmark.session.comparison import PlainSessionComparison


class TestPlainSessionComparison:
    def _row(self, criterion_id: str, better: str, values: Dict[str, Optional[float]]) -> ScoredCriterion:
        criterion = Criterion(
            id=criterion_id,
            title=f"Title of {criterion_id}",
            measure=criterion_id,
            better=better,
            next_step="Build it.",
            nobody_wins=False,
        )
        return ScoredCriterion(criterion=criterion, values=values, ranks={}, winner=None)

    def _matrix(self, rows: List[ScoredCriterion]) -> ScoreMatrix:
        return ScoreMatrix(rows=rows, gaps=[], versions={}, usage={}, tracked=[])

    def test_the_subject_and_the_baseline_are_the_harness_and_the_plain_session(self) -> None:
        comparison = PlainSessionComparison()

        assert comparison.subject == "harness-scaffold"
        assert comparison.baseline == "plain-session"

    @pytest.mark.parametrize(
        ("better", "subject", "baseline", "beaten"),
        [
            pytest.param("higher", 2.0, 1.0, True, id="higher-won"),
            pytest.param("higher", 1.0, 2.0, False, id="higher-lost"),
            pytest.param("higher", 1.0, 1.0, False, id="higher-tied"),
            pytest.param("lower", 1.0, 2.0, True, id="lower-won"),
            pytest.param("lower", 2.0, 1.0, False, id="lower-lost"),
            pytest.param("lower", 1.0, 1.0, False, id="lower-tied"),
            pytest.param("higher", None, 1.0, None, id="subject-not-measured"),
            pytest.param("lower", 1.0, None, None, id="baseline-not-measured"),
            pytest.param("higher", None, None, None, id="neither-measured"),
        ],
    )
    def test_the_harness_beats_the_plain_session_only_when_strictly_better(
        self, better: str, subject: Optional[float], baseline: Optional[float], beaten: Optional[bool]
    ) -> None:
        row = self._row("tokens", better, {"harness-scaffold": subject, "plain-session": baseline})

        (verdict,) = PlainSessionComparison().verdicts(self._matrix([row]))

        assert verdict.subject == subject
        assert verdict.baseline == baseline
        assert verdict.beaten is beaten

    def test_a_contender_the_row_does_not_name_is_not_measured(self) -> None:
        row = self._row("tokens", "lower", {"bmad": 1.0})

        (verdict,) = PlainSessionComparison().verdicts(self._matrix([row]))

        assert verdict.subject is None
        assert verdict.baseline is None
        assert verdict.beaten is None

    def test_there_is_one_verdict_per_row_in_order(self) -> None:
        rows = [
            self._row(criterion_id, "higher", {"harness-scaffold": 1.0, "plain-session": 0.0})
            for criterion_id in ("tokens", "approval-gates", "spec-ids")
        ]

        verdicts = PlainSessionComparison().verdicts(self._matrix(rows))

        assert [verdict.criterion_id for verdict in verdicts] == ["tokens", "approval-gates", "spec-ids"]
        assert [verdict.title for verdict in verdicts] == [row.criterion.title for row in rows]

    def test_an_unknown_direction_is_refused(self) -> None:
        row = self._row("tokens", "sideways", {"harness-scaffold": 1.0, "plain-session": 2.0})

        with pytest.raises(ValueError, match="sideways"):
            PlainSessionComparison().verdicts(self._matrix([row]))
