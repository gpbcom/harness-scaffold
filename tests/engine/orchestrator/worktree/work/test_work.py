from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path

# First-party imports
from hscaffold.engine.orchestrator.worktree.work.work import WorktreeWork
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.worktree.worktree import Worktree

TICKET = "T9.99"


class TestWorktreeWork:
    def _git(self, cwd: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    def _summary(self, worktree: Worktree) -> str:
        return asyncio.run(WorktreeWork().summary(worktree))

    def test_an_untouched_worktree_has_no_change(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            worktree = asyncio.run(folder.create("K01"))
            assert self._summary(worktree) == WorktreeWork.NONE == "No change yet."
        finally:
            asyncio.run(folder.remove_all())

    def test_the_summary_lists_each_change_one_line_each_sorted_by_path(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            worktree = asyncio.run(folder.create("K01"))
            (worktree.path / "README.md").write_text("# Changed\n", encoding="utf-8")
            (worktree.path / "src" / "app.py").unlink()
            (worktree.path / "docs").mkdir()
            (worktree.path / "docs" / "new.md").write_text("new\n", encoding="utf-8")
            (worktree.path / "alpha.txt").write_text("alpha\n", encoding="utf-8")
            assert self._summary(worktree).splitlines() == [
                "modified README.md",
                "added alpha.txt",
                "added docs/new.md",
                "deleted src/app.py",
            ]
        finally:
            asyncio.run(folder.remove_all())

    def test_an_untracked_file_is_listed_as_added(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            worktree = asyncio.run(folder.create("K01"))
            (worktree.path / "notes é.txt").write_text("untracked\n", encoding="utf-8")
            assert self._summary(worktree) == "added notes é.txt"
        finally:
            asyncio.run(folder.remove_all())

    def test_work_copied_from_the_checkout_is_not_the_workers_change(self, sample_repository: Path) -> None:
        (sample_repository / "README.md").write_text("# Earlier\n", encoding="utf-8")
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            worktree = asyncio.run(folder.create("K01"))
            assert self._summary(worktree) == WorktreeWork.NONE
            (worktree.path / "README.md").write_text("# Later\n", encoding="utf-8")
            assert self._summary(worktree) == "modified README.md"
        finally:
            asyncio.run(folder.remove_all())

    def test_the_base_tree_the_head_and_the_commits_are_unchanged_afterwards(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            worktree = asyncio.run(folder.create("K01"))
            (worktree.path / "README.md").write_text("# Changed\n", encoding="utf-8")
            (worktree.path / "extra.txt").write_text("extra\n", encoding="utf-8")
            head = self._git(worktree.path, "rev-parse", "HEAD")
            count = self._git(worktree.path, "rev-list", "--count", "HEAD")
            status = self._git(worktree.path, "status", "--porcelain")
            first = self._summary(worktree)
            second = self._summary(worktree)
            assert first == second
            assert self._git(worktree.path, "rev-parse", "HEAD") == head == worktree.start_commit
            assert self._git(worktree.path, "rev-list", "--count", "HEAD") == count
            assert self._git(sample_repository, "rev-list", "--count", "HEAD") == count
            assert self._git(worktree.path, "status", "--porcelain") == status
        finally:
            asyncio.run(folder.remove_all())
