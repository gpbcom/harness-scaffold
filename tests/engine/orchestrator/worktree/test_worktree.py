from __future__ import annotations

# Standard library imports
import asyncio
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder


def git(cwd: Path, *arguments: str) -> str:
    done = subprocess.run(["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8")
    return done.stdout.strip()


def listed(checkout: Path) -> List[Path]:
    text = git(checkout, "worktree", "list", "--porcelain")
    return [Path(line[len("worktree ") :]).resolve() for line in text.splitlines() if line.startswith("worktree ")]


class TestWorktreeFolder:
    CHILD_CODE: ClassVar[str] = (
        "import asyncio, sys, time\n"
        "from pathlib import Path\n"
        "from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder\n"
        "folder = WorktreeFolder(Path(sys.argv[1]), sys.argv[2])\n"
        "worktree = asyncio.run(folder.create('K01'))\n"
        "print(worktree.path, flush=True)\n"
        "time.sleep(600)\n"
    )

    def test_the_folder_sits_beside_the_checkout(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, "T5.03")
        assert folder.path == sample_repository.parent / ".sample répo-hscaffold"

    def test_a_wave_of_two_workers_gets_two_distinct_worktrees(
        self, sample_repository: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        scratch = tmp_path / "scratch"
        scratch.mkdir()
        for name in ("TMPDIR", "TEMP", "TMP"):
            monkeypatch.setenv(name, str(scratch))
        monkeypatch.setattr(tempfile, "tempdir", None)
        folder = WorktreeFolder(sample_repository, "T5.03")
        try:
            first = asyncio.run(folder.create("K01"))
            second = asyncio.run(folder.create("K02"))
            assert first.path != second.path
            assert first.path.parent == folder.path
            assert second.path.parent == folder.path
            system_temporary = Path(tempfile.gettempdir()).resolve()
            for worktree in (first, second):
                assert system_temporary not in worktree.path.resolve().parents
        finally:
            asyncio.run(folder.remove_all())

    def test_create_copies_the_uncommitted_work_of_the_checkout(self, sample_repository: Path) -> None:
        (sample_repository / "README.md").write_text("# Changed\n", encoding="utf-8")
        (sample_repository / "notes é.txt").write_text("untracked\n", encoding="utf-8")
        folder = WorktreeFolder(sample_repository, "T5.03")
        try:
            worktree = asyncio.run(folder.create("K01"))
            assert (worktree.path / "README.md").read_text(encoding="utf-8") == "# Changed\n"
            assert (worktree.path / "notes é.txt").read_text(encoding="utf-8") == "untracked\n"
        finally:
            asyncio.run(folder.remove_all())

    def test_the_base_tree_and_the_start_commit_describe_the_copied_state(self, sample_repository: Path) -> None:
        (sample_repository / "README.md").write_text("# Changed\n", encoding="utf-8")
        (sample_repository / "extra.txt").write_text("untracked\n", encoding="utf-8")
        folder = WorktreeFolder(sample_repository, "T5.03")
        try:
            worktree = asyncio.run(folder.create("K01"))
            assert worktree.start_commit == git(sample_repository, "rev-parse", "HEAD")
            assert worktree.base_tree == git(worktree.path, "write-tree")
            assert worktree.base_tree != git(sample_repository, "rev-parse", "HEAD^{tree}")
        finally:
            asyncio.run(folder.remove_all())

    def test_ignored_files_are_not_copied(self, sample_repository: Path) -> None:
        (sample_repository / ".gitignore").write_text("*.log\n", encoding="utf-8")
        (sample_repository / "debug.log").write_text("noise\n", encoding="utf-8")
        folder = WorktreeFolder(sample_repository, "T5.03")
        try:
            worktree = asyncio.run(folder.create("K01"))
            assert not (worktree.path / "debug.log").exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_create_and_remove_make_no_commit(self, sample_repository: Path) -> None:
        before = git(sample_repository, "rev-list", "--count", "HEAD")
        folder = WorktreeFolder(sample_repository, "T5.03")
        worktree = asyncio.run(folder.create("K01"))
        assert git(worktree.path, "rev-list", "--count", "HEAD") == before
        asyncio.run(folder.remove(worktree))
        asyncio.run(folder.remove_all())
        assert git(sample_repository, "rev-list", "--count", "HEAD") == before

    def test_remove_deletes_the_worktree(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, "T5.03")
        worktree = asyncio.run(folder.create("K01"))
        asyncio.run(folder.remove(worktree))
        assert not worktree.path.exists()
        assert listed(sample_repository) == [sample_repository]
        asyncio.run(folder.remove(worktree))
        asyncio.run(folder.remove_all())

    def test_remove_all_leaves_only_the_main_checkout(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, "T5.03")
        asyncio.run(folder.create("K01"))
        asyncio.run(folder.create("K02"))
        assert asyncio.run(folder.remove_all()) == 2
        assert listed(sample_repository) == [sample_repository]
        assert not folder.path.exists()

    def test_a_failed_run_leaves_no_worktree(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, "T5.03")

        async def failing_run() -> None:
            try:
                await folder.create("K01")
                await folder.create("K02")
                raise RuntimeError("the run failed")
            finally:
                await folder.remove_all()

        with pytest.raises(RuntimeError):
            asyncio.run(failing_run())
        assert listed(sample_repository) == [sample_repository]
        assert not folder.path.exists()

    def test_a_killed_run_leaves_its_worktree_until_the_next_clean_up(self, sample_repository: Path) -> None:
        child = subprocess.Popen(
            [sys.executable, "-c", self.CHILD_CODE, str(sample_repository), "T5.03"],
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        try:
            assert child.stdout is not None
            created = Path(child.stdout.readline().strip())
        finally:
            child.kill()
            child.wait()
            if child.stdout is not None:
                child.stdout.close()
        assert created.exists()
        folder = WorktreeFolder(sample_repository, "T5.03")
        assert asyncio.run(folder.remove_all()) == 1
        assert not created.exists()
        assert listed(sample_repository) == [sample_repository]

    def test_a_second_remove_all_removes_nothing(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, "T5.03")
        asyncio.run(folder.create("K01"))
        assert asyncio.run(folder.remove_all()) == 1
        assert asyncio.run(folder.remove_all()) == 0

    def test_create_over_a_leftover_folder_of_the_same_task_succeeds(self, sample_repository: Path) -> None:
        folder = WorktreeFolder(sample_repository, "T5.03")
        leftover = folder.worktree_path("K01")
        leftover.mkdir(parents=True)
        (leftover / "stale.txt").write_text("stale\n", encoding="utf-8")
        try:
            worktree = asyncio.run(folder.create("K01"))
            assert worktree.path == leftover.resolve()
            assert not (worktree.path / "stale.txt").exists()
        finally:
            asyncio.run(folder.remove_all())

    def test_paths_lists_the_worktrees_of_the_ticket_only(self, sample_repository: Path) -> None:
        mine = WorktreeFolder(sample_repository, "T5.03")
        other = WorktreeFolder(sample_repository, "T5.04")
        try:
            first = asyncio.run(mine.create("K01"))
            second = asyncio.run(mine.create("K02"))
            asyncio.run(other.create("K01"))
            assert asyncio.run(mine.paths()) == sorted([first.path.resolve(), second.path.resolve()])
            assert len(asyncio.run(other.paths())) == 1
        finally:
            asyncio.run(mine.remove_all())
            asyncio.run(other.remove_all())
