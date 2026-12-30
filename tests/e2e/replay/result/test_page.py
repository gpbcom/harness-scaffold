from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple

import pytest

from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.replay.comparison.delta import MeasureDelta
from tests.e2e.replay.result.page import ReplayPage


class TestReplayPage:
    def _spread(self, sample: str, measure: str, median: float) -> MeasureSpread:
        return MeasureSpread(
            contender="harness-scaffold",
            sample=sample,
            measure=measure,
            median=median,
            low=median - 2.0,
            high=median + 2.0,
            runs=3,
        )

    def _delta(self, ticket: str, measure: str, current: float, changed: float, worse: bool) -> MeasureDelta:
        return MeasureDelta(
            ticket=ticket,
            measure=measure,
            better="lower",
            current=self._spread(ticket, measure, current),
            changed=self._spread(ticket, measure, changed),
            worse=worse,
        )

    def _deltas(self) -> List[MeasureDelta]:
        return [
            self._delta("archive", "review-findings", 3.5, 9.5, True),
            self._delta("reading", "tokens", 12.5, 13.5, False),
        ]

    def _text(self, flagged: bool = True, mode: str = "full", cost_usd: float = 1.5) -> str:
        return ReplayPage().render("planner to sonnet", "catalog-tier", self._deltas(), flagged, mode, cost_usd)

    def _section(self, text: str, heading: str) -> str:
        return text.split(f"\n{heading}\n", 1)[1].split("\n## ", 1)[0]

    def _rows(self, section: str) -> List[List[str]]:
        return [
            [cell.strip() for cell in line.strip().strip("|").split("|")]
            for line in section.splitlines()
            if line.startswith("|")
        ]

    def _numbers(self, cell: str) -> Tuple[float, float, float]:
        found = re.fullmatch(r"([\d.]+) \[([\d.]+), ([\d.]+)\]", cell)
        assert found is not None, cell
        return float(found.group(1)), float(found.group(2)), float(found.group(3))

    def test_the_text_starts_with_the_title_and_the_sections_follow_in_order(self) -> None:
        text = self._text()
        assert text.startswith(ReplayPage.TITLE)
        assert [line for line in text.splitlines() if line.startswith("## ")] == list(ReplayPage.SECTIONS)
        assert text.endswith("\n")

    def test_the_change_section_names_the_change_its_kind_and_the_mode(self) -> None:
        section = self._section(self._text(), "## Change")
        assert "planner to sonnet" in section
        assert "catalog-tier" in section
        assert "full" in section

    def test_the_comparison_holds_one_row_per_delta_with_its_spreads_and_verdict(self) -> None:
        rows = self._rows(self._section(self._text(), "## Comparison"))
        assert rows[0] == ["Ticket", "Measure", "Current", "Changed", "Worse"]
        body = rows[2:]
        assert [(row[0], row[1], row[4]) for row in body] == [
            ("archive", "review-findings", "yes"),
            ("reading", "tokens", "no"),
        ]
        assert self._numbers(body[0][2]) == (3.5, 1.5, 5.5)
        assert self._numbers(body[0][3]) == (9.5, 7.5, 11.5)
        assert self._numbers(body[1][2]) == (12.5, 10.5, 14.5)
        assert self._numbers(body[1][3]) == (13.5, 11.5, 15.5)

    @pytest.mark.parametrize(
        ("flagged", "written", "absent"),
        [(True, ReplayPage.FLAG_LINE, ReplayPage.CLEAR_LINE), (False, ReplayPage.CLEAR_LINE, ReplayPage.FLAG_LINE)],
    )
    def test_the_verdict_says_whether_the_change_is_flagged(self, flagged: bool, written: str, absent: str) -> None:
        text = self._text(flagged=flagged)
        assert written in self._section(text, "## Verdict")
        assert absent not in text

    @pytest.mark.parametrize(("mode", "held"), [("stand-in", True), ("full", False)])
    def test_only_the_stand_in_mode_writes_the_stand_in_line(self, mode: str, held: bool) -> None:
        text = self._text(mode=mode)
        assert (ReplayPage.STAND_IN_LINE in text) is held
        assert (ReplayPage.STAND_IN_LINE in self._section(text, "## Change")) is held

    def test_the_cost_is_written_to_four_decimals(self) -> None:
        assert "0.1235 USD" in self._section(self._text(cost_usd=0.123456), "## Cost")

    @pytest.mark.parametrize("mode", ["pending", "paid", ""])
    def test_an_unknown_mode_is_refused(self, mode: str) -> None:
        with pytest.raises(ValueError, match=r"\S"):
            self._text(mode=mode)

    def test_writing_creates_the_parent_folder(self, tmp_path: Path) -> None:
        target = tmp_path / "docs" / "head-to-head" / "replay.md"
        assert ReplayPage().write("# Page\n", target) == target
        assert target.read_text(encoding="utf-8") == "# Page\n"
