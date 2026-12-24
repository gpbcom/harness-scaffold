from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable, Dict, List, Optional

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.board.branches import BranchesCommand
from hscaffold.command.board.show.show import ShowCommand
from hscaffold.command.hscaffold import HscaffoldCommand
from tests.module.board.board.sample_roadmap import SampleRoadmap


class TestShow:
    HEADER = "board: demo roadmap on no tool"
    TICKETS = ["T1.01", "T1.02", "T1.03", "T1.04", "T2.01", "T2.02"]
    COLOUR_TERMINAL: Dict[str, Optional[str]] = {"NO_COLOR": None, "COLUMNS": "200", "TERM": "xterm-256color"}

    @pytest.fixture
    def project(self, repository: Path) -> Path:
        SampleRoadmap().write(repository)
        return repository

    def test_board_alone_prints_the_header_and_every_ticket(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board"])

        assert result.exit_code == 0, result.output
        assert self.HEADER in result.stdout
        assert [ticket for ticket in self.TICKETS if ticket not in result.stdout] == []

    def test_the_plain_option_prints_no_escape_byte_on_a_colour_terminal(self, project: Path) -> None:
        application = HscaffoldCommand().application()

        result = CliRunner().invoke(application, ["board", "--plain"], env=self.COLOUR_TERMINAL, color=True)

        assert result.exit_code == 0, result.output
        assert self.HEADER in result.stdout
        assert b"\x1b" not in result.stdout_bytes

    def test_no_color_prints_no_escape_byte(self, project: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["board"])

        assert result.exit_code == 0, result.output
        assert self.HEADER in result.stdout
        assert b"\x1b" not in result.stdout_bytes

    def test_the_json_option_prints_json(self, project: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["board", "--json"])

        assert result.exit_code == 0, result.output
        screen = json.loads(result.stdout)
        assert screen["project"] == "demo"
        assert len(screen["phases"]) == 2

    def test_the_phase_option_keeps_one_phase(self, project: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["board", "--json", "--phase", "P2"])

        assert result.exit_code == 0, result.output
        assert len(json.loads(result.stdout)["phases"]) == 1

    def test_an_unknown_phase_leaves_with_the_usage_code(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "--phase", "P9"])

        assert result.exit_code == 2
        assert "No phase P9" in result.output

    @pytest.mark.parametrize(
        "listed", ["--sync", "--plain", "--phase", "--json", BranchesCommand.NAME, BranchesCommand.PRUNE_NAME]
    )
    def test_the_help_lists_the_options_and_the_sub_commands(
        self, repository: Path, invoke: Callable[[List[str]], Result], listed: str
    ) -> None:
        result = invoke(["board", "--help"])

        assert result.exit_code == 0, result.output
        assert listed in re.sub(r"\x1b\[[0-9;]*m", "", result.stdout)

    def test_the_branches_sub_command_does_not_print_the_board(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", BranchesCommand.NAME])

        assert result.exit_code == 0, result.output
        assert "feature/shipped-work" in result.stdout
        assert self.HEADER not in result.stdout

    def test_the_board_changes_no_file(
        self, project: Path, invoke: Callable[[List[str]], Result], git: Callable[..., str]
    ) -> None:
        before = git(project, "status", "--porcelain", "--untracked-files=all")

        result = invoke(["board"])

        assert result.exit_code == 0, result.output
        assert git(project, "status", "--porcelain", "--untracked-files=all") == before

    def test_the_command_is_named_after_its_group(self) -> None:
        assert ShowCommand.NAME == "board"

    @pytest.mark.parametrize("text", ["HELP", "SYNC_HELP", "PLAIN_HELP", "PHASE_HELP", "JSON_HELP"])
    def test_the_help_texts_are_written(self, text: str) -> None:
        assert getattr(ShowCommand, text)
