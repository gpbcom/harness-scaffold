from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.backup.backup import BranchBackup
from hscaffold.module.board.branch.exception import SEBranchBackupFailed


class TestFailure:
    def _assert_clean(
        self, repository: Path, git: Callable[..., str], common_folder: Path, branches: List[str]
    ) -> None:
        folder = common_folder / "hscaffold" / "backups"
        assert not folder.is_dir() or [p for p in folder.iterdir() if p.suffix == ".bundle"] == []
        assert git(repository, "for-each-ref", "refs/hscaffold-backup/") == ""
        leftovers = [p for p in common_folder.rglob("*") if p.is_file() and "index" in p.name and p.name != "index"]
        assert leftovers == []
        for name in branches:
            assert git(repository, "rev-parse", "--verify", f"refs/heads/{name}").strip()

    def test_a_file_where_the_folder_should_be_fails_the_backup(
        self,
        repository: Path,
        backup: BranchBackup,
        common_folder: Path,
        branches: List[str],
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
    ) -> None:
        (common_folder / "hscaffold").mkdir(exist_ok=True)
        (common_folder / "hscaffold" / "backups").write_text("in the way", encoding="utf-8")
        with pytest.raises(SEBranchBackupFailed):
            asyncio.run(backup.write([verdict(branches[0])], None))
        assert (common_folder / "hscaffold" / "backups").is_file()
        for name in branches:
            assert git(repository, "rev-parse", "--verify", f"refs/heads/{name}").strip()

    def test_a_branch_that_does_not_exist_fails_the_backup(
        self,
        repository: Path,
        backup: BranchBackup,
        common_folder: Path,
        branches: List[str],
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
    ) -> None:
        with pytest.raises(SEBranchBackupFailed):
            asyncio.run(backup.write([verdict(branches[0]), verdict("feature/ghost")], None))
        self._assert_clean(repository, git, common_folder, branches)
