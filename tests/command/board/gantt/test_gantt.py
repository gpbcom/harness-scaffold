from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest
from typer.testing import Result

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.schedule.exception import SETicketScheduleOptionError, SETicketScheduleRoadmapError


class TestGanttCommand:
    def test_the_board_group_lists_gantt(self, repository: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["board", "--help"])

        assert result.exit_code == 0, result.output
        assert "gantt" in result.output

    @pytest.mark.parametrize("option", ["--check", "--calibrate", "--pilots", "--write"])
    def test_its_help_shows_each_option(
        self, repository: Path, invoke: Callable[[List[str]], Result], option: str
    ) -> None:
        result = invoke(["board", "gantt", "--help"])

        assert result.exit_code == 0, result.output
        assert option in result.output

    def test_write_without_calibrate_is_an_invalid_input(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "gantt", "--write"])

        assert isinstance(result.exception, SETicketScheduleOptionError), result.output
        assert result.exception.exit_code == ExitCode.USAGE

    def test_a_repository_with_no_roadmap_is_an_invalid_input_naming_the_folder(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "gantt"])

        assert isinstance(result.exception, SETicketScheduleRoadmapError), result.output
        assert result.exception.exit_code == ExitCode.USAGE
        assert "docs/specs/00-vision/roadmap/phases" in result.exception.cause
        assert not (repository / "docs").exists()
