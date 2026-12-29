from __future__ import annotations

# Standard library imports
import asyncio
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchUnavailableError
from hscaffold.engine.orchestrator.worktree.scratch.home.home import ScratchHome
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder


class TestScratchHome:
    CHILD_CODE: ClassVar[str] = (
        "import asyncio, sys, time\n"
        "from pathlib import Path\n"
        "from hscaffold.engine.orchestrator.worktree.scratch.home.home import ScratchHome\n"
        "home = ScratchHome(Path(sys.argv[1]))\n"
        "lock = home.hold(sys.argv[2])\n"
        "asyncio.run(home.worktrees.create(sys.argv[2]))\n"
        "print('ready', flush=True)\n"
        "time.sleep(600)\n"
    )

    def _git(self, cwd: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    def _listed(self, checkout: Path) -> List[Path]:
        text = self._git(checkout, "worktree", "list", "--porcelain")
        prefix = "worktree "
        return [Path(line[len(prefix) :]).resolve() for line in text.splitlines() if line.startswith(prefix)]

    @pytest.fixture
    def checkout(self, tmp_path: Path) -> Path:
        checkout = (tmp_path / "my project é").resolve()
        checkout.mkdir()
        self._git(checkout, "init")
        self._git(checkout, "config", "user.name", "Test")
        self._git(checkout, "config", "user.email", "test@example.com")
        (checkout / "README.md").write_text("# Sample\n", encoding="utf-8")
        self._git(checkout, "add", "-A")
        self._git(checkout, "commit", "-m", "Start")
        return checkout

    def test_the_folder_sits_beside_the_checkout_and_not_in_the_system_temporary_folder(
        self, checkout: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        temporary = tmp_path / "temporary"
        temporary.mkdir()
        for name in ("TMPDIR", "TEMP", "TMP"):
            monkeypatch.setenv(name, str(temporary))
        monkeypatch.setattr(tempfile, "tempdir", None)
        home = ScratchHome(checkout)
        assert home.root == checkout
        assert home.path == checkout.parent / ".my project é-hscaffold"
        assert Path(tempfile.gettempdir()).resolve() not in home.path.parents

    def test_a_new_task_is_a_safe_name_that_starts_with_the_process_id_and_differs_each_time(
        self, checkout: Path
    ) -> None:
        home = ScratchHome(checkout)
        first = home.new_task()
        second = home.new_task()
        for task in (first, second):
            assert re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", task)
            assert task.startswith(f"{os.getpid()}-")
        assert first != second

    def test_the_entry_and_the_lock_are_named_after_the_task(self, checkout: Path) -> None:
        home = ScratchHome(checkout)
        assert home.entry_path("42-abcd") == home.path / "scratch-42-abcd"
        assert home.lock_path("42-abcd") == home.path / "scratch-42-abcd.lock"

    def test_hold_then_free_leaves_no_lock_file_and_a_second_free_is_safe(self, checkout: Path) -> None:
        home = ScratchHome(checkout)
        task = home.new_task()
        lock = home.hold(task)
        assert lock.held
        assert home.lock_path(task).exists()
        home.free(task, lock)
        assert not lock.held
        assert not home.lock_path(task).exists()
        assert not home.path.exists()
        home.free(task, lock)
        assert not home.lock_path(task).exists()

    def test_a_task_that_another_holder_locks_cannot_be_held(self, checkout: Path) -> None:
        holder = ScratchHome(checkout)
        task = holder.new_task()
        lock = holder.hold(task)
        try:
            with pytest.raises(SEScratchUnavailableError):
                ScratchHome(checkout).hold(task)
        finally:
            holder.free(task, lock)

    def test_sweep_keeps_an_entry_whose_lock_another_holder_keeps(self, checkout: Path) -> None:
        holder = ScratchHome(checkout)
        task = holder.new_task()
        lock = holder.hold(task)
        try:
            worktree = asyncio.run(holder.worktrees.create(task))
            assert asyncio.run(ScratchHome(checkout).sweep()) == 0
            assert worktree.path.is_dir()
            assert holder.lock_path(task).exists()
            assert worktree.path in self._listed(checkout)
        finally:
            asyncio.run(holder.worktrees.remove_all())
            holder.free(task, lock)

    def test_sweep_removes_a_worktree_that_has_no_lock_file(self, checkout: Path) -> None:
        home = ScratchHome(checkout)
        task = home.new_task()
        worktree = asyncio.run(home.worktrees.create(task))
        assert not home.lock_path(task).exists()
        assert asyncio.run(home.sweep()) == 1
        assert not worktree.path.exists()
        assert [path for path in self._listed(checkout) if home.path in path.parents] == []

    def test_sweep_deletes_a_free_lock_file_that_has_no_entry(self, checkout: Path) -> None:
        home = ScratchHome(checkout)
        task = home.new_task()
        home.path.mkdir(parents=True)
        home.lock_path(task).write_bytes(b"")
        assert asyncio.run(home.sweep()) == 0
        assert not home.lock_path(task).exists()

    def test_sweep_removes_what_a_killed_command_left(self, checkout: Path) -> None:
        home = ScratchHome(checkout)
        task = home.new_task()
        child = subprocess.Popen(
            [sys.executable, "-c", self.CHILD_CODE, str(checkout), task],
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        try:
            assert child.stdout is not None
            said = child.stdout.readline().strip()
        finally:
            child.kill()
            child.wait()
            if child.stdout is not None:
                child.stdout.close()
        assert said == "ready"
        assert home.entry_path(task).is_dir()
        assert home.lock_path(task).exists()
        assert asyncio.run(home.sweep()) == 1
        assert not home.entry_path(task).exists()
        assert not home.lock_path(task).exists()
        assert self._listed(checkout) == [checkout]
        assert asyncio.run(home.sweep()) == 0

    def test_sweep_never_removes_the_worktree_of_a_ticket(self, checkout: Path) -> None:
        folder = WorktreeFolder(checkout, "T1.01")
        try:
            worktree = asyncio.run(folder.create("K01"))
            assert asyncio.run(ScratchHome(checkout).sweep()) == 0
            assert worktree.path.is_dir()
            assert worktree.path in self._listed(checkout)
        finally:
            asyncio.run(folder.remove_all())

    def test_sweep_outside_git_removes_an_orphan_folder_and_raises_nothing(self, tmp_path: Path) -> None:
        project = tmp_path / "plain project é"
        project.mkdir()
        home = ScratchHome(project)
        entry = home.entry_path(home.new_task())
        entry.mkdir(parents=True)
        (entry / "stale.txt").write_text("stale\n", encoding="utf-8")
        assert asyncio.run(home.sweep()) == 1
        assert not entry.exists()
