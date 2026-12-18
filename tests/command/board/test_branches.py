from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import Result

from tests.command.board.conftest import HARNESS_YAML, LIVE_BRANCH, MERGED_BRANCH, OPEN_BRANCH


class TestBranches:
    def test_each_kind_of_branch_has_its_verdict(
        self, repository: Path, invoke: Callable[[List[str]], Result], verdict_line: Callable[[str, str], str]
    ) -> None:
        result = invoke(["board", "branches"])
        assert result.exit_code == 0, result.output
        assert "keep" in verdict_line(result.stdout, "main")
        assert "keep" in verdict_line(result.stdout, "develop")
        assert "keep" in verdict_line(result.stdout, OPEN_BRANCH)
        assert "open" in verdict_line(result.stdout, OPEN_BRANCH)
        assert "merged" in verdict_line(result.stdout, MERGED_BRANCH)
        assert "live" in verdict_line(result.stdout, LIVE_BRANCH)

    def test_branches_changes_nothing(
        self, repository: Path, invoke: Callable[[List[str]], Result], branches: Callable[[Path], List[str]]
    ) -> None:
        before = branches(repository)
        assert invoke(["board", "branches"]).exit_code == 0
        assert branches(repository) == before

    def test_without_develop_it_works_and_says_the_main_branch_is_the_base(
        self,
        repository: Path,
        invoke: Callable[[List[str]], Result],
        git: Callable[..., str],
        verdict_line: Callable[[str, str], str],
    ) -> None:
        git(repository, "branch", "-D", "develop")
        result = invoke(["board", "branches"])
        assert result.exit_code == 0, result.output
        assert "main" in result.stdout
        assert not [line for line in result.stdout.splitlines() if line.lstrip().startswith("develop")]
        assert "live" in verdict_line(result.stdout, LIVE_BRANCH)

    def test_a_shallow_clone_finishes_and_a_branch_it_cannot_compare_is_live(
        self,
        repository: Path,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        invoke: Callable[[List[str]], Result],
        git: Callable[..., str],
        verdict_line: Callable[[str, str], str],
    ) -> None:
        clone = tmp_path / "shallow"
        subprocess.run(
            ["git", "clone", "-q", "--depth", "1", "--no-single-branch", repository.as_uri(), str(clone)],
            check=True,
            capture_output=True,
        )
        for branch in ("develop", LIVE_BRANCH):
            git(clone, "branch", branch, f"origin/{branch}")
        (clone / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
        monkeypatch.chdir(clone)
        result = invoke(["board", "branches"])
        assert result.exit_code == 0, result.output
        assert "live" in verdict_line(result.stdout, LIVE_BRANCH)

    def test_the_output_has_no_backslash_and_the_same_order_on_a_second_run(
        self, repository: Path, invoke: Callable[[List[str]], Result]
    ) -> None:
        first = invoke(["board", "branches"])
        second = invoke(["board", "branches"])
        assert first.exit_code == 0
        assert "\\" not in first.stdout
        assert first.stdout == second.stdout
