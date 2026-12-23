from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder

TICKET = "T9.99"


class TestWorktreeCleanup:
    def test_remove_all_keeps_the_kept_worktree_and_removes_the_others(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            kept = asyncio.run(folder.create("K01"))
            other = asyncio.run(folder.create("K02"))
            folder.keep.keep(kept)
            removed = asyncio.run(folder.remove_all())
            assert removed == 1
            assert kept.path.is_dir()
            assert not other.path.exists()
            assert folder.keep.marker("K01").is_file()
            assert asyncio.run(folder.paths()) == [kept.path]
        finally:
            folder.keep.release("K01")
            asyncio.run(folder.remove_all())

    def test_remove_all_logs_each_kept_path_as_a_warning(
        self, sample_repository: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            kept = asyncio.run(folder.create("K01"))
            folder.keep.keep(kept)
            caplog.clear()
            asyncio.run(folder.remove_all())
            messages = [record.getMessage() for record in caplog.records if record.levelname == "WARNING"]
            assert f"Kept the worktree {kept.path} of a task not integrated." in messages
        finally:
            folder.keep.release("K01")
            asyncio.run(folder.remove_all())

    def test_a_second_remove_all_removes_nothing_more(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            kept = asyncio.run(folder.create("K01"))
            asyncio.run(folder.create("K02"))
            folder.keep.keep(kept)
            assert asyncio.run(folder.remove_all()) == 1
            assert asyncio.run(folder.remove_all()) == 0
            assert kept.path.is_dir()
        finally:
            folder.keep.release("K01")
            asyncio.run(folder.remove_all())

    def test_the_folder_stays_while_a_worktree_is_kept(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            kept = asyncio.run(folder.create("K01"))
            folder.keep.keep(kept)
            asyncio.run(folder.remove_all())
            assert folder.path.is_dir()
        finally:
            folder.keep.release("K01")
            asyncio.run(folder.remove_all())

    def test_create_for_a_kept_task_removes_the_old_worktree_and_releases_its_marker(
        self, sample_repository: Path
    ) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            old = asyncio.run(folder.create("K01"))
            (old.path / "old.txt").write_text("earlier work\n", encoding="utf-8")
            folder.keep.keep(old)
            fresh = asyncio.run(folder.create("K01"))
            assert fresh.path == old.path
            assert not (fresh.path / "old.txt").exists()
            assert not folder.keep.marker("K01").exists()
            assert not folder.keep.is_kept(fresh.path)
        finally:
            asyncio.run(folder.remove_all())

    def test_remove_releases_the_marker(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        try:
            worktree = asyncio.run(folder.create("K01"))
            folder.keep.keep(worktree)
            asyncio.run(folder.remove(worktree))
            assert not worktree.path.exists()
            assert not folder.keep.marker("K01").exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_with_nothing_kept_remove_all_removes_everything_and_the_folder(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, TICKET)
        first = asyncio.run(folder.create("K01"))
        second = asyncio.run(folder.create("K02"))
        assert asyncio.run(folder.remove_all()) == 2
        assert not first.path.exists()
        assert not second.path.exists()
        assert not folder.path.exists()
