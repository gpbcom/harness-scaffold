from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import time
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.github.board.state.board_lock import BoardLock
from tests.harness.board.unblocking.helpers import (
    board_columns,
    cache_path,
    cached_items,
    card_moves,
    failing_gh,
    merge_ticket,
    prepare,
    recording_gh,
)
from tests.harness.roadmap_gantt.helpers import MERGED, run_script

TICKETS = "tickets/tickets.py"
FIRST = "T0.02"
SECOND = "T0.03"
WAITING = "T1.01"
SYNCING = "📌 Board: syncing"
WAIT_S = 60.0


def placed(repo: Path) -> List[str]:
    if not cache_path(repo).is_file():
        return []
    return list(json.loads(cache_path(repo).read_text(encoding="utf-8")).get("placed", []))


def wait_for_the_sync(repo: Path, ticket: str) -> None:
    """Wait until the sync started in the background has placed a ticket and released the board."""
    limit = time.monotonic() + WAIT_S
    while ticket not in placed(repo):
        assert time.monotonic() < limit, (repo / ".git" / "erp" / "board-sync.log").read_text(encoding="utf-8")
        time.sleep(0.1)
    with BoardLock().held(repo, "the test", wait_limit_s=WAIT_S):
        return


def watch(repo: Path, path: str) -> subprocess.CompletedProcess[str]:
    return run_script(TICKETS, repo, "watch", WAITING, "--once", path=path)


class TestMergeFollower:
    @pytest.fixture(autouse=True)
    def fast_and_offline(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        monkeypatch.setenv("HS_BOARD_PAUSE_S", "0")
        monkeypatch.setenv("HS_CLOSED_ISSUES", "")
        monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "config"))

    def test_the_watch_moves_the_card_of_a_merged_ticket_to_done(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {FIRST: "review"})
        merge_ticket(repo, FIRST)
        path, calls = recording_gh(tmp_path)
        result = watch(repo, path)
        assert result.returncode == 0, result.stderr
        assert f"{SYNCING} the cards after the merge of {MERGED}, {FIRST}" in result.stdout
        wait_for_the_sync(repo, FIRST)
        assert (FIRST, "done") in card_moves(calls)
        assert cached_items(repo)[FIRST] == "done"
        assert board_columns(repo)[FIRST] == "done"

    def test_the_watch_starts_no_sync_once_the_board_holds_every_merge(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path)
        path, calls = recording_gh(tmp_path)
        assert run_script("github/board.py", repo, "sync", path=path).returncode == 0
        before = card_moves(calls)
        result = watch(repo, path)
        assert result.returncode == 0, result.stderr
        assert SYNCING not in result.stdout
        assert not (repo / ".git" / "erp" / "board-sync.log").exists()
        assert card_moves(calls) == before

    def test_a_sync_cut_off_half_way_is_started_again(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {SECOND: "review"})
        merge_ticket(repo, FIRST)
        merge_ticket(repo, SECOND)
        refusing, _, _ = failing_gh(tmp_path, "refusing", refused=[SECOND])
        assert run_script("github/board.py", repo, "sync", path=refusing).returncode != 0
        assert cached_items(repo)[FIRST] == "done"
        assert placed(repo) == []
        path, calls = recording_gh(tmp_path)
        assert SYNCING in watch(repo, path).stdout
        wait_for_the_sync(repo, SECOND)
        assert (SECOND, "done") in card_moves(calls)

    def test_the_sync_of_the_branches_follows_the_merges_too(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {FIRST: "review"})
        merge_ticket(repo, FIRST)
        path, calls = recording_gh(tmp_path)
        result = run_script(TICKETS, repo, "sync", path=path)
        assert result.returncode == 0, result.stderr
        assert SYNCING in result.stdout
        wait_for_the_sync(repo, FIRST)
        assert (FIRST, "done") in card_moves(calls)

    def test_a_dry_run_of_the_sync_of_the_branches_starts_nothing(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path)
        merge_ticket(repo, FIRST)
        path, _ = recording_gh(tmp_path)
        result = run_script(TICKETS, repo, "sync", "--dry-run", path=path)
        assert result.returncode == 0, result.stderr
        assert SYNCING not in result.stdout
        assert not (repo / ".git" / "erp" / "board-sync.log").exists()

    def test_another_repository_than_the_boards_own_is_never_synced(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        (tmp_path / "own").mkdir()
        (tmp_path / "other").mkdir()
        own, other = prepare(tmp_path / "own"), prepare(tmp_path / "other")
        merge_ticket(other, FIRST)
        path, _ = recording_gh(tmp_path)
        monkeypatch.chdir(other)
        script = Path(__file__).resolve().parents[4] / ".claude" / "scripts" / TICKETS
        result = subprocess.run(
            ["python3", str(script), "sync"],
            cwd=other,
            env={**os.environ, "HS_REPOSITORY": str(own), "PATH": f"{path}{os.pathsep}{os.environ['PATH']}"},
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        assert SYNCING not in result.stdout
