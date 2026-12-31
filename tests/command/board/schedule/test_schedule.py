from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import Callable, List, Tuple

# Third-party imports
import pytest
from typer.testing import Result

# First-party imports
from hscaffold.command.board.board import BoardCommand
from hscaffold.command.board.schedule.schedule import ScheduleCommand
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter


class TestScheduleCommand:
    def squashed(self, text: str) -> str:
        return "".join(text.split())

    @pytest.fixture
    def project(self, repository: Path) -> Path:
        path = repository / "harness.yaml"
        text = path.read_text(encoding="utf-8")
        chosen = text.replace("modules:\n", "  - {id: codex, scope: project}\nmodules:\n")
        path.write_text(f"{chosen}  board: true\n", encoding="utf-8")
        return repository

    @pytest.fixture
    def guarded(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> Callable[[List[str]], Tuple[int, str]]:
        def run(arguments: List[str]) -> Tuple[int, str]:
            monkeypatch.setenv("NO_COLOR", "1")
            monkeypatch.setenv("COLUMNS", "200")
            app = HscaffoldCommand().application()

            def application(prog_name: str) -> None:
                app(arguments, prog_name=prog_name)

            try:
                code = int(ErrorReport().guard(application, "hscaffold"))
            except SystemExit as error:
                code = int(error.code or 0)
            captured = capsys.readouterr()
            return code, captured.out + captured.err

        return run

    def test_the_command_is_named_schedule(self) -> None:
        assert ScheduleCommand.NAME == "schedule"

    @pytest.mark.parametrize("text", ["HELP", "TOOL_HELP", "CLOUD_HELP"])
    def test_the_help_texts_are_written(self, text: str) -> None:
        assert getattr(ScheduleCommand, text)

    def test_the_board_group_holds_the_schedule_command(self) -> None:
        assert isinstance(BoardCommand().schedule, ScheduleCommand)

    def test_the_help_shows_the_tool_and_cloud_options(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "schedule", "--help"])

        assert result.exit_code == 0, result.output
        plain = re.sub(r"\x1b\[[0-9;]*m", "", result.stdout)
        assert "--tool" in plain
        assert "--cloud" in plain

    def test_it_shows_the_task_the_project_folder_and_the_steps_of_each_app(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "schedule"])

        assert result.exit_code == 0, result.output
        shown = self.squashed(result.stdout)
        assert "hscaffold-babysit" in shown
        assert self.squashed(str(project.resolve())) in shown
        for step in (*ClaudeCodeAdapter.SCHEDULER_STEPS, *CodexAdapter.SCHEDULER_STEPS):
            assert self.squashed(step) in shown

    def test_with_a_tool_it_shows_only_the_guide_of_that_app(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "schedule", "--tool", "codex"])

        assert result.exit_code == 0, result.output
        shown = self.squashed(result.stdout)
        for step in CodexAdapter.SCHEDULER_STEPS:
            assert self.squashed(step) in shown
        for step in set(ClaudeCodeAdapter.SCHEDULER_STEPS) - set(CodexAdapter.SCHEDULER_STEPS):
            assert self.squashed(step) not in shown

    def test_a_cloud_task_is_refused_and_the_refusal_says_why(
        self, project: Path, guarded: Callable[[List[str]], Tuple[int, str]]
    ) -> None:
        code, output = guarded(["board", "schedule", "--cloud"])

        assert code == 1, output
        shown = self.squashed(output)
        assert "scheduled-run" in shown
        assert "freshclone" in shown
