from __future__ import annotations

# Standard library imports
import asyncio
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.git.exception import SEGitError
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
    STAND_IN_GIT: ClassVar[str] = (
        "#!{python}\n"
        "import shutil, subprocess, sys\n"
        "from pathlib import Path\n"
        "arguments = sys.argv[1:]\n"
        "marks = Path({marks!r})\n"
        "if arguments[2:4] == ['worktree', {sub_command!r}]:\n"
        "    number = len(list(marks.iterdir()))\n"
        "    (marks / str(number)).write_text(' '.join(arguments), encoding='utf-8')\n"
        "    if number < {failures} and arguments[3] == 'add':\n"
        "        target = Path(arguments[-2])\n"
        "        target.mkdir(parents=True, exist_ok=True)\n"
        "        (target / 'busy.txt').write_text('a concurrent Git operation', encoding='utf-8')\n"
        "    if number < {failures} and arguments[3] == 'list':\n"
        "        removed = Path('.git', 'worktrees', 'being-removed')\n"
        "        (removed / 'locked').mkdir(parents=True)\n"
        "        (removed / 'gitdir').write_text(str(Path.cwd().parent / 'gone' / '.git'), encoding='utf-8')\n"
        "        code = subprocess.run([{git!r}, *arguments]).returncode\n"
        "        shutil.rmtree(removed)\n"
        "        sys.exit(code)\n"
        "sys.exit(subprocess.run([{git!r}, *arguments]).returncode)\n"
    )

    def _stand_in_git(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, sub_command: str, failures: int) -> Path:
        real = shutil.which("git")
        assert real is not None
        marks = tmp_path / "calls"
        marks.mkdir()
        folder = tmp_path / "bin"
        folder.mkdir()
        script = folder / "git"
        source = self.STAND_IN_GIT.format(
            python=sys.executable, marks=str(marks), sub_command=sub_command, failures=failures, git=real
        )
        script.write_text(source, encoding="utf-8")
        script.chmod(0o755)
        monkeypatch.setenv("PATH", f"{folder}{os.pathsep}{os.environ.get('PATH', '')}")
        monkeypatch.setattr(WorktreeFolder, "GIT_BACKOFF_MS", 1)
        return marks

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

    @pytest.mark.skipif(sys.platform == "win32", reason="The stand-in Git is a script.")
    def test_an_add_that_a_concurrent_git_operation_breaks_is_retried(
        self, sample_repository: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        marks = self._stand_in_git(tmp_path, monkeypatch, "add", failures=1)
        folder = WorktreeFolder(sample_repository, "T5.03")
        try:
            worktree = asyncio.run(folder.create("K01"))
            assert worktree.path == folder.worktree_path("K01").resolve()
            assert not (worktree.path / "busy.txt").exists()
            assert (worktree.path / "README.md").exists()
            assert len(list(marks.iterdir())) == 2
            assert worktree.path in listed(sample_repository)
        finally:
            asyncio.run(folder.remove_all())

    @pytest.mark.skipif(sys.platform == "win32", reason="The stand-in Git is a script.")
    def test_an_add_that_keeps_failing_raises_after_the_last_attempt_with_the_fatal_line_of_git(
        self, sample_repository: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        marks = self._stand_in_git(tmp_path, monkeypatch, "add", failures=WorktreeFolder.GIT_ATTEMPTS + 1)
        folder = WorktreeFolder(sample_repository, "T5.03")
        try:
            with pytest.raises(SEGitError) as caught:
                asyncio.run(folder.create("K01"))
            assert len(list(marks.iterdir())) == WorktreeFolder.GIT_ATTEMPTS
            cause = caught.value.__cause__
            assert isinstance(cause, SEGitError)
            assert "already exists" in cause.cause
            assert listed(sample_repository) == [sample_repository]
            assert not folder.worktree_path("K01").exists()
        finally:
            asyncio.run(folder.remove_all())

    @pytest.mark.skipif(sys.platform == "win32", reason="The stand-in Git is a script.")
    def test_a_list_that_a_worktree_being_removed_breaks_is_retried(
        self, sample_repository: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        folder = WorktreeFolder(sample_repository, "T5.03")
        try:
            first = asyncio.run(folder.create("K01"))
            marks = self._stand_in_git(tmp_path, monkeypatch, "list", failures=1)
            assert asyncio.run(folder.paths()) == [first.path]
            assert len(list(marks.iterdir())) == 2
            assert not (sample_repository / ".git" / "worktrees" / "being-removed").exists()
        finally:
            asyncio.run(folder.remove_all())
