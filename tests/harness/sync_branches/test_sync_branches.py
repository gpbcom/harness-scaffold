from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path
from typing import Dict

import pytest

from tests.harness.tickets.helpers import branch_with_commit, git, make_repo, repo_root
from tests.harness.tickets.sync.helpers import run_env

HOOK = repo_root() / ".claude" / "hooks" / "session" / "sync_branches.py"
MERGED = "feature/merged"
DONE_LINE = "Sync done"


def hook_env(main: Path, **extra: str) -> Dict[str, str]:
    env = run_env(main)
    for name in ("CI", "HS_BRANCH_SYNC"):
        env.pop(name, None)
    env.update(extra)
    return env


def run_hook(cwd: Path, env: Dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOK)],
        cwd=cwd,
        input='{"hook_event_name": "SessionStart"}',
        check=False,
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )


def a_merged_branch(tmp_path: Path) -> Path:
    main = make_repo(tmp_path)
    branch_with_commit(main, MERGED, "merged.txt", "merged\n", "merged work")
    git(main, "merge", "-q", "--no-ff", MERGED, "-m", "merge")
    return main


def sync_log(main: Path) -> Path:
    return main / ".git" / "erp" / "sync.log"


def wait_for_the_sync(main: Path) -> str:
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        text = sync_log(main).read_text(encoding="utf-8") if sync_log(main).is_file() else ""
        if DONE_LINE in text:
            return text
        time.sleep(0.2)
    raise AssertionError(f"The sync did not finish: {sync_log(main)}")


class TestSyncBranches:
    def test_the_hook_returns_at_once_silently_and_the_sync_runs_in_the_background(self, tmp_path: Path) -> None:
        main = a_merged_branch(tmp_path)
        started = time.monotonic()
        result = run_hook(main, hook_env(main))
        assert time.monotonic() - started < 10
        assert result.returncode == 0, result.stderr
        assert result.stdout == ""
        text = wait_for_the_sync(main)
        assert f"{MERGED} deleted" in text
        assert MERGED not in git(main, "branch", "--list", MERGED)

    @pytest.mark.parametrize(("name", "value"), [("HS_BRANCH_SYNC", "0"), ("CI", "true")])
    def test_the_hook_does_nothing_when_the_environment_turns_it_off(
        self, tmp_path: Path, name: str, value: str
    ) -> None:
        main = a_merged_branch(tmp_path)
        result = run_hook(main, hook_env(main, **{name: value}))
        assert result.returncode == 0, result.stderr
        assert result.stdout == ""
        assert not sync_log(main).exists()
        assert MERGED in git(main, "branch", "--list", MERGED)

    def test_the_hook_does_nothing_in_a_linked_worktree(self, tmp_path: Path) -> None:
        main = a_merged_branch(tmp_path)
        tree = tmp_path / "linked"
        git(main, "worktree", "add", "-q", "-b", "feature/linked", str(tree), "develop")
        result = run_hook(tree, hook_env(main))
        assert result.returncode == 0, result.stderr
        assert result.stdout == ""
        assert not sync_log(main).exists()

    def test_the_hook_exits_0_outside_a_repository(self, tmp_path: Path) -> None:
        folder = tmp_path / "nowhere"
        folder.mkdir()
        result = run_hook(folder, hook_env(folder))
        assert result.returncode == 0, result.stderr
        assert result.stdout == ""
