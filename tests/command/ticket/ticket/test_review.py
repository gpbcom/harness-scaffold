from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import Result

from tests.command.ticket.helpers import write_plan

USAGE_TEXT = "Give exactly one of --start and --end."


class TestTicketReviewCommand:
    def test_a_review_started_then_ended_writes_its_time_in_the_progress_file(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        write_plan(project, "T1.01", approved=True)

        started = invoke(["ticket", "review", "T1.01", "--start"])
        ended = invoke(["ticket", "review", "T1.01", "--end"])

        assert started.exit_code == 0, started.output
        assert ended.exit_code == 0, ended.output
        progress = (project / "docs" / "tickets" / "T1.01" / "PROGRESS.md").read_text(encoding="utf-8")
        assert "Code review started." in progress
        assert re.search(r"Code review ended after \d{2}:\d{2}:\d{2} \(\d+ s\)\.", progress), progress

    @pytest.mark.parametrize("flags", [["--start", "--end"], []])
    def test_a_review_without_exactly_one_flag_is_a_usage_error(
        self, flags: List[str], project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        write_plan(project, "T1.01", approved=True)

        result = invoke(["ticket", "review", "T1.01", *flags])

        assert result.exit_code == 2, result.output
        assert USAGE_TEXT in result.output
        assert not (project / "docs" / "tickets" / "T1.01" / "PROGRESS.md").exists()

    def test_a_review_ended_before_it_started_fails(self, project: Path, invoke: Callable[[List[str]], Result]) -> None:
        write_plan(project, "T1.01", approved=True)

        result = invoke(["ticket", "review", "T1.01", "--end"])

        assert result.exit_code == 1, result.output
