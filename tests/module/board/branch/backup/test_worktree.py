from __future__ import annotations

# Standard library imports
import asyncio
import os
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict
from hscaffold.module.board.branch.backup.backup import BranchBackup


class TestWorktree:
    def _dirty(self, repository: Path, git: Callable[..., str], tmp_path: Path) -> Path:
        worktree = tmp_path / "linked"
        git(repository, "worktree", "add", "-q", "-b", "feature/wt", str(worktree))
        (worktree / "README.md").write_text("# Changed\n", encoding="utf-8")
        (worktree / "src" / "app.py").unlink()
        (worktree / "fresh.txt").write_text("fresh\n", encoding="utf-8")
        return worktree.resolve()

    def _references(self, bundle: Path, repository: Path, git: Callable[..., str]) -> List[str]:
        lines = git(repository, "bundle", "list-heads", str(bundle)).splitlines()
        return [line.split(" ", 1)[1] for line in lines if " refs/hscaffold-backup/" in line]

    def test_the_uncommitted_work_is_in_the_bundle(
        self,
        repository: Path,
        backup: BranchBackup,
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
        tmp_path: Path,
    ) -> None:
        worktree = self._dirty(repository, git, tmp_path)
        bundle = asyncio.run(backup.write([verdict("feature/wt", worktree=worktree)], None))
        references = self._references(bundle, repository, git)
        assert len(references) == 1
        assert references[0].startswith("refs/hscaffold-backup/")
        clone = tmp_path / "clone"
        git(tmp_path, "init", "-q", str(clone))
        git(clone, "fetch", "-q", str(bundle), "refs/hscaffold-backup/*:refs/saved/*")
        saved = git(clone, "for-each-ref", "--format=%(refname)", "refs/saved/").split()[0]
        assert git(clone, "show", f"{saved}:README.md") == "# Changed\n"
        assert git(clone, "show", f"{saved}:fresh.txt") == "fresh\n"
        assert "src/app.py" not in git(clone, "ls-tree", "-r", "--name-only", saved).splitlines()

    def test_the_status_and_the_index_of_the_worktree_are_unchanged(
        self,
        repository: Path,
        backup: BranchBackup,
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
        tmp_path: Path,
    ) -> None:
        worktree = self._dirty(repository, git, tmp_path)
        status = git(worktree, "status", "--porcelain=v1", "--untracked-files=all")
        staged = git(worktree, "ls-files", "-s")
        asyncio.run(backup.write([verdict("feature/wt", worktree=worktree)], None))
        assert git(worktree, "status", "--porcelain=v1", "--untracked-files=all") == status
        assert git(worktree, "ls-files", "-s") == staged

    def test_a_clean_worktree_adds_no_reference(
        self,
        repository: Path,
        backup: BranchBackup,
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
        tmp_path: Path,
    ) -> None:
        worktree = tmp_path / "clean"
        git(repository, "worktree", "add", "-q", "-b", "feature/wt", str(worktree))
        bundle = asyncio.run(backup.write([verdict("feature/wt", worktree=worktree.resolve())], None))
        assert self._references(bundle, repository, git) == []

    def test_it_works_with_no_author_configured(
        self,
        repository: Path,
        backup: BranchBackup,
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        worktree = self._dirty(repository, git, tmp_path)
        git(repository, "config", "--unset", "user.name")
        git(repository, "config", "--unset", "user.email")
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        for name in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "EMAIL"):
            monkeypatch.delenv(name, raising=False)
        bundle = asyncio.run(backup.write([verdict("feature/wt", worktree=worktree)], None))
        assert len(self._references(bundle, repository, git)) == 1

    def test_nothing_is_left_in_the_repository_after_a_success(
        self,
        repository: Path,
        backup: BranchBackup,
        verdict: Callable[..., BranchVerdict],
        git: Callable[..., str],
        common_folder: Path,
        tmp_path: Path,
    ) -> None:
        worktree = self._dirty(repository, git, tmp_path)
        asyncio.run(backup.write([verdict("feature/wt", worktree=worktree)], None))
        assert git(repository, "for-each-ref", "refs/hscaffold-backup/") == ""
        leftovers = [p for p in common_folder.rglob("*") if p.is_file() and "index" in p.name and p.name != "index"]
        assert leftovers == []
