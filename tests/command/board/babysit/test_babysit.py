from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, List, Tuple

import pytest
from typer.testing import Result

from hscaffold.command.board.babysit.babysit import BabysitCommand
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.terminal.error.report import ErrorReport


class TestBabysitCommand:
    @pytest.fixture
    def project(self, repository: Path) -> Path:
        with (repository / "harness.yaml").open("a", encoding="utf-8") as file:
            file.write("  board: true\n")
        return repository

    @pytest.fixture
    def guarded(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> Callable[[], Tuple[int, str]]:
        def run() -> Tuple[int, str]:
            monkeypatch.setenv("NO_COLOR", "1")
            monkeypatch.setenv("COLUMNS", "200")
            app = HscaffoldCommand().application()

            def application(prog_name: str) -> None:
                app(["board", "babysit"], prog_name=prog_name)

            try:
                code = int(ErrorReport().guard(application, "hscaffold"))
            except SystemExit as error:
                code = int(error.code or 0)
            captured = capsys.readouterr()
            return code, captured.out + captured.err

        return run

    def test_the_command_is_named_babysit(self) -> None:
        assert BabysitCommand.NAME == "babysit"

    def test_the_help_text_is_written(self) -> None:
        assert BabysitCommand.HELP

    def test_the_help_shows_the_help_text_and_no_json_option(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "babysit", "--help"])

        assert result.exit_code == 0, result.output
        plain = " ".join(re.sub(r"\x1b\[[0-9;]*m|[│|]", " ", result.stdout).split())
        assert BabysitCommand.HELP in plain
        assert "--json" not in plain

    def test_on_plain_git_it_says_there_is_no_pull_request(
        self, project: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "babysit"])

        assert result.exit_code == 0, result.output
        assert "no pull request" in result.stdout.lower()

    def test_without_a_harness_file_it_leaves_with_the_usage_code(
        self, project: Path, guarded: Callable[[], Tuple[int, str]]
    ) -> None:
        (project / "harness.yaml").unlink()

        code, output = guarded()

        assert code == 2, output
        assert "harness.yaml" in output

    @pytest.mark.parametrize("content", ["project: [\n", "unknown-section: true\n"])
    def test_an_invalid_harness_file_leaves_with_the_usage_code(
        self, project: Path, guarded: Callable[[], Tuple[int, str]], content: str
    ) -> None:
        (project / "harness.yaml").write_text(content, encoding="utf-8")

        code, output = guarded()

        assert code == 2, output
        assert "harness.yaml" in output

    def test_with_the_board_module_off_it_leaves_with_the_usage_code(
        self, project: Path, guarded: Callable[[], Tuple[int, str]]
    ) -> None:
        path = project / "harness.yaml"
        path.write_text(path.read_text(encoding="utf-8").replace("board: true", "board: false"), encoding="utf-8")

        code, output = guarded()

        assert code == 2, output
        assert "modules.board" in output

    def test_a_second_run_exits_and_says_the_same(self, project: Path, invoke: Callable[[List[str]], Result]) -> None:
        first = invoke(["board", "babysit"])

        second = invoke(["board", "babysit"])

        assert (second.exit_code, second.stdout) == (first.exit_code, first.stdout)
        assert second.exit_code == 0, second.output
