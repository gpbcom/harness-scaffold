from __future__ import annotations

import shlex
import subprocess
from pathlib import Path
from typing import Callable, List

import pytest
from typer.testing import Result

from hscaffold.module.board.branch.exception import SEBranchBackupFailed
from tests.command.board.conftest import LIVE_BRANCH, MERGED_BRANCH, OPEN_BRANCH


class TestPrune:
    def _bundles(self, repository: Path, git: Callable[..., str]) -> List[Path]:
        common = (repository / git(repository, "rev-parse", "--git-common-dir").strip()).resolve()
        return sorted((common / "hscaffold" / "backups").glob("*"))

    def test_prune_deletes_the_merged_branch_and_keeps_the_others(
        self, repository: Path, invoke: Callable[[List[str]], Result], branches: Callable[[Path], List[str]]
    ) -> None:
        result = invoke(["board", "prune"])
        assert result.exit_code == 0, result.output
        remaining = branches(repository)
        assert MERGED_BRANCH not in remaining
        for kept in ("main", "develop", LIVE_BRANCH, OPEN_BRANCH):
            assert kept in remaining

    def test_the_bundle_exists_and_the_printed_command_restores_the_deleted_branch(
        self,
        repository: Path,
        invoke: Callable[[List[str]], Result],
        git: Callable[..., str],
        branches: Callable[[Path], List[str]],
    ) -> None:
        result = invoke(["board", "prune"])
        assert result.exit_code == 0, result.output
        assert [path for path in self._bundles(repository, git) if path.suffix == ".bundle"]
        lines = [line for line in result.stdout.splitlines() if "git " in line and ".bundle" in line]
        assert lines, result.stdout
        command = lines[0][lines[0].index("git ") :]
        subprocess.run(shlex.split(command), cwd=repository, check=True, capture_output=True)
        assert MERGED_BRANCH in branches(repository)

    def test_force_never_deletes_the_main_and_development_branches(
        self, repository: Path, invoke: Callable[[List[str]], Result], branches: Callable[[Path], List[str]]
    ) -> None:
        invoke(["board", "prune", "--force"])
        remaining = branches(repository)
        assert "main" in remaining
        assert "develop" in remaining

    def test_without_develop_it_works_and_says_the_main_branch_is_the_base(
        self,
        repository: Path,
        invoke: Callable[[List[str]], Result],
        git: Callable[..., str],
        branches: Callable[[Path], List[str]],
    ) -> None:
        git(repository, "branch", "-D", "develop")
        result = invoke(["board", "prune"])
        assert result.exit_code == 0, result.output
        assert "main" in result.stdout
        assert "main" in branches(repository)

    def test_a_bundle_that_cannot_be_written_deletes_nothing_and_fails(
        self,
        repository: Path,
        invoke: Callable[[List[str]], Result],
        git: Callable[..., str],
        branches: Callable[[Path], List[str]],
    ) -> None:
        common = (repository / git(repository, "rev-parse", "--git-common-dir").strip()).resolve()
        (common / "hscaffold").write_text("a file where the backup folder should be\n", encoding="utf-8")
        before = branches(repository)
        result = invoke(["board", "prune"])
        assert isinstance(result.exception, SEBranchBackupFailed)
        assert result.exception.exit_code != 0
        assert branches(repository) == before

    def test_dry_run_deletes_nothing_and_writes_no_bundle(
        self,
        repository: Path,
        invoke: Callable[[List[str]], Result],
        git: Callable[..., str],
        branches: Callable[[Path], List[str]],
    ) -> None:
        before = branches(repository)
        result = invoke(["board", "prune", "--dry-run"])
        assert result.exit_code == 0, result.output
        assert branches(repository) == before
        assert self._bundles(repository, git) == []

    def test_the_output_has_no_backslash(self, repository: Path, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["board", "prune", "--dry-run"])
        assert "\\" not in result.stdout

    @pytest.mark.parametrize("option", ["--dry-run", "--rebase-live", "--force"])
    def test_the_help_of_prune_lists_its_options(
        self, repository: Path, invoke: Callable[[List[str]], Result], option: str
    ) -> None:
        result = invoke(["board", "prune", "--help"])
        assert result.exit_code == 0
        assert option in result.stdout
