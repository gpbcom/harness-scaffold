from __future__ import annotations

# Standard library imports
import asyncio
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.rule.efficiency.collect.helpers import SampleProject


class TestQueue:
    def _line(self, root: Path, figures: Dict[str, JsonValue]) -> str:
        data: Dict[str, JsonValue] = {"ticket": "T9.01", "done": False}
        data.update(figures)
        return SampleProject(root).build().collection().ticket_line(TicketFacts.model_validate(data))

    @pytest.mark.parametrize("seconds", [0, 90])
    def test_a_ticket_line_gives_the_time_from_approval_to_the_first_build_run(
        self, tmp_path: Path, seconds: int
    ) -> None:
        line = self._line(tmp_path, {"approval-to-start-s": seconds})

        assert line.startswith("T9.01: 0 calls")
        assert f"approval to first build run {seconds} s" in line
        assert "held by" not in line

    def test_a_ticket_line_says_that_a_missing_time_is_not_known(self, tmp_path: Path) -> None:
        line = self._line(tmp_path, {})

        assert "approval to first build run not known" in line
        assert "approval to first build run not known s" not in line
        assert "held by" not in line

    @pytest.mark.parametrize(
        ("reasons", "text"),
        [
            (["areas overlap"], "held by: areas overlap"),
            (["areas overlap", "T4.01 is not done"], "held by: areas overlap; T4.01 is not done"),
        ],
    )
    def test_a_ticket_line_gives_the_held_reasons(self, tmp_path: Path, reasons: List[str], text: str) -> None:
        line = self._line(tmp_path, {"held-reasons": list(reasons)})

        assert text in line

    def test_the_collected_lines_carry_the_figures_of_each_ticket(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path).build()
        start = datetime(2026, 1, 2, tzinfo=UTC)
        progress = TicketProgressFile(project.folder("T9.01"))
        progress.add_event("Plan approved", start)
        progress.add_event("Held by the start rule: areas overlap", start + timedelta(seconds=10))
        progress.add_event("Build run started", start + timedelta(seconds=120))

        facts = asyncio.run(project.reader().read(project.PHASE))
        lines = project.collection().lines(facts)

        first = next(line for line in lines if line.startswith("T9.01: "))
        second = next(line for line in lines if line.startswith("T9.02: "))
        assert "approval to first build run 120 s" in first
        assert "held by: areas overlap" in first
        assert "approval to first build run not known" in second
        assert "held by" not in second
