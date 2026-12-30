from __future__ import annotations

import re
from pathlib import Path
from typing import List

import pytest

from tests.e2e.benchmark.catalog.criterion import Criterion
from tests.e2e.benchmark.claim.claim import ClaimCheck
from tests.e2e.benchmark.page.page import ResultPage
from tests.e2e.benchmark.score.gap import CriterionGap
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.row import ScoredCriterion
from tests.e2e.benchmark.session.verdict import CriterionVerdict
from tests.e2e.benchmark.spread.spread import MeasureSpread


class TestResultPage:
    def _criterion(self, criterion_id: str, title: str) -> Criterion:
        return Criterion(
            id=criterion_id,
            title=title,
            measure="count",
            better="higher",
            next_step="Build it.",
            nobody_wins=False,
        )

    def _matrix(self, gaps: List[CriterionGap]) -> ScoreMatrix:
        won = ScoredCriterion(
            criterion=self._criterion("approval-gates", "Approval gates"),
            values={"harness-scaffold": 0.75, "bmad": 0.5, "openspec": None},
            ranks={"harness-scaffold": 1, "bmad": 2},
            winner="harness-scaffold",
        )
        open_row = ScoredCriterion(
            criterion=self._criterion("drift-check", "Drift check"),
            values={"harness-scaffold": None, "bmad": None, "openspec": None},
            ranks={},
            winner=None,
        )
        return ScoreMatrix(
            rows=[won, open_row],
            gaps=gaps,
            versions={"harness-scaffold": "1.0.0", "bmad": "6.2.1", "openspec": "0.9.3"},
            usage={"harness-scaffold": (900, 0.5), "bmad": (800, 1.23456), "openspec": (700, 0.0)},
            tracked=["community", "maturity"],
        )

    def _gaps(self) -> List[CriterionGap]:
        return [CriterionGap(criterion_id="drift-check", reason="not measured", next_step="Run it in full.")]

    def _spreads(self) -> List[MeasureSpread]:
        return [
            MeasureSpread(contender="bmad", sample="new", measure="tokens", median=12.5, low=10.5, high=14.5, runs=3),
            MeasureSpread(
                contender="openspec", sample="existing", measure="minutes", median=22.5, low=20.5, high=24.5, runs=4
            ),
        ]

    def _text(self, mode: str = "full") -> str:
        return ResultPage().render(self._matrix(self._gaps()), self._spreads(), [], mode)

    def _section(self, text: str, heading: str) -> str:
        return text.split(f"\n{heading}\n", 1)[1].split("\n## ", 1)[0]

    def _cells(self, section: str, key: str) -> List[str]:
        rows = [
            [cell.strip() for cell in line.strip().strip("|").split("|")]
            for line in section.splitlines()
            if line.startswith("|")
        ]
        return next(cells for cells in rows if key in cells[0])

    def test_the_text_starts_with_the_title_and_the_sections_follow_in_order(self) -> None:
        text = self._text()
        assert text.startswith(ResultPage.TITLE)
        assert [line for line in text.splitlines() if line.startswith("## ")] == list(ResultPage.SECTIONS)

    def test_the_stand_in_mode_writes_the_stand_in_line(self) -> None:
        run = self._section(self._text("stand-in"), "## Run")
        assert "stand-in" in run
        assert ResultPage.STAND_IN_LINE in run

    def test_the_full_mode_leaves_the_stand_in_line_out(self) -> None:
        text = self._text("full")
        assert "full" in self._section(text, "## Run")
        assert ResultPage.STAND_IN_LINE not in text

    @pytest.mark.parametrize("mode", ["", "Full", "dry-run"])
    def test_an_unknown_mode_is_refused(self, mode: str) -> None:
        with pytest.raises(ValueError, match="mode"):
            self._text(mode)

    def test_every_version_is_a_row(self) -> None:
        versions = self._section(self._text(), "## Versions")
        for contender, version in self._matrix([]).versions.items():
            assert version in self._cells(versions, contender)

    def test_a_value_not_measured_reads_not_measured(self) -> None:
        cells = self._cells(self._section(self._text(), "## Matrix"), "approval-gates")
        assert "Approval gates" in cells[1]
        assert sorted(cells[2:-1]) == ["0.50", "0.75", "not measured"]
        assert cells[-1] == "harness-scaffold"

    def test_a_row_without_a_winner_reads_none(self) -> None:
        cells = self._cells(self._section(self._text(), "## Matrix"), "drift-check")
        assert cells[2:] == ["not measured", "not measured", "not measured", "none"]

    def test_a_gap_lists_the_criterion_the_reason_and_the_next_step(self) -> None:
        cells = self._cells(self._section(self._text(), "## Gaps"), "drift-check")
        assert cells[1:] == ["not measured", "Run it in full."]

    def test_no_gap_reads_none(self) -> None:
        text = ResultPage().render(self._matrix([]), self._spreads(), [], "full")
        assert "None." in self._section(text, "## Gaps").splitlines()

    def test_every_spread_is_a_row(self) -> None:
        section = self._section(self._text(), "## Spread")
        for spread in self._spreads():
            cells = self._cells(section, spread.contender)
            assert cells[1:3] == [spread.sample, spread.measure]
            for cell, number in zip(cells[3:6], (spread.median, spread.low, spread.high), strict=True):
                assert float(cell) == number
            assert cells[6] == str(spread.runs)

    def test_nothing_unstable_reads_stable(self) -> None:
        assert "Stable." in self._section(self._text(), "## Stability").splitlines()

    def test_each_unstable_name_is_written(self) -> None:
        unstable = ["defects-found", "ambiguities-found"]
        text = ResultPage().render(self._matrix([]), [], unstable, "full")
        section = self._section(text, "## Stability")
        assert "Stable." not in section
        bullets = [line for line in section.splitlines() if line.startswith("- ")]
        assert len(bullets) == len(unstable)
        for name in unstable:
            assert any(name in bullet for bullet in bullets)

    @pytest.mark.parametrize(
        ("contender", "tokens", "cost"),
        [("harness-scaffold", "900", "0.5000"), ("bmad", "800", "1.2346"), ("openspec", "700", "0.0000")],
    )
    def test_the_cost_of_the_tokens_has_four_decimals(self, contender: str, tokens: str, cost: str) -> None:
        cells = self._cells(self._section(self._text(), "## Tokens and cost"), contender)
        assert tokens in cells
        assert any(cost in cell for cell in cells)

    @pytest.mark.parametrize("item", ["community", "maturity"])
    def test_community_and_maturity_are_tracked_and_not_scored(self, item: str) -> None:
        text = self._text()
        tracked = self._section(text, "## Tracked, not scored")
        assert f"- {item}: tracked beside the result, not scored" in tracked.splitlines()
        assert item not in self._section(text, "## Matrix")

    def test_two_renders_of_the_same_input_are_equal(self) -> None:
        assert self._text() == self._text()

    @pytest.mark.parametrize("mode", ResultPage.MODES)
    def test_the_text_claims_to_beat_nobody(self, mode: str) -> None:
        pattern = ClaimCheck(Path(__file__).resolve().parents[4]).pattern()
        assert re.search(pattern, self._text(mode), re.IGNORECASE) is None

    def test_writing_creates_the_folders_and_keeps_utf_8_and_line_feeds(self, tmp_path: Path) -> None:
        target = tmp_path / "docs" / "head-to-head" / "result.md"
        text = "# Result\n\nCafé\n"
        assert ResultPage().write(text, target) == target
        assert target.read_bytes() == text.encode("utf-8")

    def _verdicts(self) -> List[CriterionVerdict]:
        return [
            CriterionVerdict("approval-gates", "approval-gates", 0.75, 0.5, True),
            CriterionVerdict("tokens", "tokens", 900.0, 800.0, False),
            CriterionVerdict("drift-check", "drift-check", None, 1.0, None),
        ]

    def _compared(self) -> str:
        return ResultPage().render(self._matrix(self._gaps()), self._spreads(), [], "full", self._verdicts())

    def test_without_verdicts_the_text_is_the_one_without_the_plain_session(self) -> None:
        text = ResultPage().render(self._matrix(self._gaps()), self._spreads(), [], "full", None)

        assert text == self._text()
        assert ResultPage.PLAIN_SESSION_SECTION not in text

    def test_with_verdicts_the_plain_session_section_follows_the_gaps(self) -> None:
        headings = [line for line in self._compared().splitlines() if line.startswith("## ")]
        after_gaps = ResultPage.SECTIONS.index("## Gaps") + 1
        expected = list(ResultPage.SECTIONS)
        expected.insert(after_gaps, ResultPage.PLAIN_SESSION_SECTION)

        assert headings == expected

    def test_the_plain_session_table_names_its_columns(self) -> None:
        cells = self._cells(self._section(self._compared(), ResultPage.PLAIN_SESSION_SECTION), "Criterion")

        assert cells == ["Criterion", "Harness-Scaffold", "Plain session", "Harness-Scaffold beats it"]

    @pytest.mark.parametrize(
        ("criterion_id", "subject", "baseline", "beaten"),
        [("approval-gates", 0.75, 0.5, "yes"), ("tokens", 900.0, 800.0, "no")],
    )
    def test_a_measured_verdict_shows_both_values_and_yes_or_no(
        self, criterion_id: str, subject: float, baseline: float, beaten: str
    ) -> None:
        section = self._section(self._compared(), ResultPage.PLAIN_SESSION_SECTION)

        cells = self._cells(section, criterion_id)

        assert [float(cells[1]), float(cells[2])] == [subject, baseline]
        assert cells[3] == beaten

    def test_a_verdict_not_measured_reads_not_measured(self) -> None:
        section = self._section(self._compared(), ResultPage.PLAIN_SESSION_SECTION)

        cells = self._cells(section, "drift-check")

        assert cells[1] == "not measured"
        assert float(cells[2]) == 1.0
        assert cells[3] == "not measured"
