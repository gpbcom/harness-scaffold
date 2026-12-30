from __future__ import annotations

from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import Result


class TestCreateCommand:
    def test_the_board_help_lists_create(self, repository: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["board", "--help"])
        assert result.exit_code == 0
        assert "create" in result.stdout

    def test_the_create_help_shows_the_dry_run_option(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "create", "--help"])
        assert result.exit_code == 0
        assert "--dry-run" in result.stdout

    def test_with_no_tool_the_roadmap_stays_in_files_and_no_board_file_is_written(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "create"])
        assert result.exit_code == 0
        assert "roadmap stays in files" in result.stdout
        assert not (repository / ".hscaffold" / "board.json").exists()

    def test_with_no_tool_a_dry_run_exits_with_success(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "create", "--dry-run"])
        assert result.exit_code == 0

    def test_without_a_harness_file_the_command_fails(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        (repository / "harness.yaml").unlink()
        result = invoke(["board", "create"])
        assert result.exit_code != 0

    def test_the_board_help_lists_refresh(self, repository: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["board", "--help"])
        assert result.exit_code == 0
        assert "refresh" in result.stdout

    def test_the_refresh_help_shows_the_dry_run_option(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "refresh", "--help"])
        assert result.exit_code == 0
        assert "--dry-run" in result.stdout

    @pytest.mark.parametrize("arguments", [["board", "refresh"], ["board", "refresh", "--dry-run"]])
    def test_with_no_tool_a_refresh_exits_with_success_and_writes_no_board_file(
        self, repository: Path, invoke: Callable[[List[str]], Result], arguments: List[str]
    ) -> None:
        result = invoke(arguments)
        assert result.exit_code == 0
        assert "roadmap stays in files" in result.stdout
        assert not (repository / ".hscaffold" / "board.json").exists()
