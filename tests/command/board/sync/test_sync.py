from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, List

from typer.testing import Result


class TestSyncCommand:
    def test_the_board_help_lists_sync_beside_the_other_commands(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "--help"])
        assert result.exit_code == 0
        listed = re.findall(r"^[^\w-]*([a-z]+)\s{2,}", result.stdout, re.MULTILINE)
        assert {"sync", "create", "publish", "branches", "prune"} <= set(listed)

    def test_the_sync_help_shows_the_dry_run_option(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "sync", "--help"])
        assert result.exit_code == 0
        assert "--dry-run" in result.stdout

    def test_with_no_tool_no_card_is_moved(self, repository: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["board", "sync"])
        assert result.exit_code == 0
        assert "no card is moved" in result.stdout

    def test_with_no_tool_a_dry_run_exits_with_success(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        result = invoke(["board", "sync", "--dry-run"])
        assert result.exit_code == 0

    def test_a_sync_changes_no_file_of_the_repository(
        self, repository: Path, invoke: Callable[[List[str]], Result], git: Callable[..., str]
    ) -> None:
        before = git(repository, "status", "--porcelain")
        result = invoke(["board", "sync"])
        assert result.exit_code == 0
        assert git(repository, "status", "--porcelain") == before

    def test_without_a_harness_file_the_command_fails(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        (repository / "harness.yaml").unlink()
        result = invoke(["board", "sync"])
        assert result.exit_code != 0
        assert "No such command" not in result.output
