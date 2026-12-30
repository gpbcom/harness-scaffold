"""The folders a killed pytest leaves in ``/tmp/pytest-of-<user>`` are swept, never a live run's (TKT-27, L-204)."""

from __future__ import annotations

# Standard library imports
import getpass
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterator, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.trees.clean_trees import CleanTrees
from bootstrap_harness.checks.trees.stale_pytest_runs import StalePytestRuns
from tests.harness.checks.test_checks import MINE, TICKET, two_tickets_at_work

REPOSITORY = Path(__file__).resolve().parents[4]
HOUR_S = 3600


def a_run(root: Path, name: str, pid: Optional[int], age_s: int) -> Path:
    """Make a numbered folder as pytest leaves it, with an xdist worker and its tests, last written ``age_s`` ago."""
    folder = root / name
    worker = folder / "popen-gw0"
    (worker / "log-state0").mkdir(parents=True)
    (worker / "test_one0").mkdir()
    (worker / "test_one0" / "file.txt").write_text("a test's file", encoding="utf-8")
    if pid is not None:
        (folder / ".lock").write_text(str(pid), encoding="utf-8")
    moment = time.time() - age_s
    for path in sorted(folder.rglob("*"), key=lambda path: len(path.parts), reverse=True):
        os.utime(path, (moment, moment), follow_symlinks=False)
    os.utime(folder, (moment, moment))
    return folder


@pytest.fixture
def dead_pid() -> int:
    gone = subprocess.Popen([sys.executable, "-c", "pass"])
    gone.wait()
    return gone.pid


@pytest.fixture
def live_pid() -> Iterator[int]:
    running = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        yield running.pid
    finally:
        running.kill()
        running.wait()


class TestPytestTempSweep:
    def test_a_killed_run_s_folder_is_removed_and_a_live_one_s_is_kept(
        self, tmp_path: Path, dead_pid: int, live_pid: int
    ) -> None:
        root = tmp_path / "pytest-of-someone"
        killed = a_run(root, "pytest-7381", dead_pid, HOUR_S)
        live = a_run(root, "pytest-7382", live_pid, 4 * HOUR_S)
        assert StalePytestRuns(root).sweep() == [killed]
        assert not killed.exists()
        assert (live / ".lock").is_file()
        assert (live / "popen-gw0" / "test_one0" / "file.txt").is_file()

    def test_a_folder_still_written_is_kept_whatever_its_lock_says(self, tmp_path: Path, dead_pid: int) -> None:
        root = tmp_path / "pytest-of-someone"
        fresh_dead = a_run(root, "pytest-1", dead_pid, 10)
        fresh_unlocked = a_run(root, "pytest-2", None, 60)
        assert StalePytestRuns(root).sweep() == []
        assert fresh_dead.is_dir()
        assert fresh_unlocked.is_dir()

    def test_a_folder_written_only_deep_down_counts_as_written(self, tmp_path: Path, dead_pid: int) -> None:
        root = tmp_path / "pytest-of-someone"
        folder = a_run(root, "pytest-3", dead_pid, HOUR_S)
        (folder / "popen-gw0" / "log-state1").mkdir()
        os.utime(folder, (time.time() - HOUR_S, time.time() - HOUR_S))
        assert StalePytestRuns(root).sweep() == []
        assert folder.is_dir()

    def test_an_old_finished_run_and_a_cleanup_s_garbage_are_removed(self, tmp_path: Path, dead_pid: int) -> None:
        root = tmp_path / "pytest-of-someone"
        finished = a_run(root, "pytest-4", None, HOUR_S)
        garbage = a_run(root, "garbage-0b5e6b6c-2c8b-4d0e-a2f1-6f8e1b2a9c3d", dead_pid, HOUR_S)
        assert StalePytestRuns(root).sweep() == sorted([finished, garbage])

    def test_nothing_but_pytest_s_numbered_folders_is_touched(self, tmp_path: Path, dead_pid: int) -> None:
        root = tmp_path / "pytest-of-someone"
        other = a_run(root, "my-notes", dead_pid, HOUR_S)
        target = a_run(root, "pytest-5", None, 60)
        (root / "pytest-current").symlink_to(target)
        (root / "pytest-9.txt").write_text("not a folder", encoding="utf-8")
        assert StalePytestRuns(root).sweep() == []
        assert other.is_dir()
        assert (root / "pytest-current").is_symlink()
        assert (root / "pytest-9.txt").is_file()

    def test_the_sweep_never_fails_a_run(self, tmp_path: Path) -> None:
        assert StalePytestRuns(tmp_path / "absent").sweep() == []
        (tmp_path / "a-file").write_text("not a folder", encoding="utf-8")
        assert StalePytestRuns(tmp_path / "a-file").sweep() == []

    def test_the_sweep_looks_where_pytest_writes(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("PYTEST_DEBUG_TEMPROOT", str(tmp_path))
        assert StalePytestRuns().pytest_root() == tmp_path.resolve() / f"pytest-of-{getpass.getuser()}"

    def test_the_next_run_of_checks_sweeps_what_a_killed_pytest_left(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, dead_pid: int
    ) -> None:
        monkeypatch.setenv("PYTEST_DEBUG_TEMPROOT", str(tmp_path / "temp"))
        killed = a_run(StalePytestRuns().pytest_root(), "pytest-7381", dead_pid, HOUR_S)
        (tmp_path / "repo").mkdir()
        repo = two_tickets_at_work(tmp_path / "repo", [MINE, f"docs/tickets/{TICKET}/"])
        CleanTrees().sweep_stale_trees(repo)
        assert not killed.exists()

    def test_the_subagent_stop_hook_sweeps_what_a_worker_s_killed_pytest_left(
        self, tmp_path: Path, dead_pid: int
    ) -> None:
        environment = {**os.environ, "PYTEST_DEBUG_TEMPROOT": str(tmp_path / "temp")}
        killed = a_run(tmp_path / "temp" / f"pytest-of-{getpass.getuser()}", "pytest-7381", dead_pid, HOUR_S)
        result = subprocess.run(
            [sys.executable, str(REPOSITORY / ".claude" / "hooks" / "check_touched.py")],
            input=json.dumps({"cwd": str(tmp_path)}),
            capture_output=True,
            text=True,
            env=environment,
            timeout=120,
        )
        assert result.returncode == 0, result.stderr
        assert not killed.exists()
