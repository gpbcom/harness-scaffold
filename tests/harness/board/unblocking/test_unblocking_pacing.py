from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.board.unblocking.helpers import (
    THROTTLE_FREE_ERROR,
    cached_items,
    cached_pending,
    card_moves,
    failing_gh,
    moved_cards,
    prepare,
    recording_gh,
    refused_moves,
    timed_moves,
)
from tests.harness.roadmap_gantt.helpers import run_script

BACKLOG = {"T1.02": "backlog", "T1.03": "backlog"}


class TestUnblockingPacing:
    @pytest.fixture(autouse=True)
    def fast_and_offline(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HS_BOARD_PAUSE_S", "0")
        monkeypatch.setenv("HS_CLOSED_ISSUES", "")

    def test_the_moves_of_the_unblocked_tickets_are_spaced(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HS_BOARD_PAUSE_S", "0.3")
        repo = prepare(tmp_path, BACKLOG)
        path, calls = recording_gh(tmp_path)
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert result.returncode == 0, result.stderr
        times: List[float] = [moment for ident, _, moment in timed_moves(calls) if ident in BACKLOG]
        assert len(times) == 2
        assert times[1] - times[0] >= 0.25

    def test_a_refused_extra_move_keeps_it_and_the_rest_pending_and_loses_none(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, BACKLOG)
        path, calls, _ = failing_gh(tmp_path, refused=["T1.03"])
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert result.returncode == 0, result.stderr
        assert ("T1.02", "ready") in card_moves(calls)
        assert "T1.03" not in moved_cards(calls)
        assert cached_items(repo)["T1.02"] == "ready"
        assert cached_items(repo)["T1.03"] == "backlog"
        assert cached_pending(repo) == {"T1.03": "ready"}

    def test_a_next_move_with_a_working_tool_makes_the_pending_moves_and_empties_them(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, BACKLOG)
        path, _, _ = failing_gh(tmp_path, refused=["T1.03"])
        first = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert first.returncode == 0, first.stderr
        assert cached_pending(repo) == {"T1.03": "ready"}
        working, calls = recording_gh(tmp_path, "working")
        second = run_script("github/board.py", repo, "move", "--ticket", "T1.02", "--status", "running", path=working)
        assert second.returncode == 0, second.stderr
        assert ("T1.03", "ready") in card_moves(calls)
        assert cached_pending(repo) == {}
        assert cached_items(repo)["T1.03"] == "ready"

    def test_a_refused_extra_write_is_reported_once_and_kept_pending(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, BACKLOG)
        path, calls, _ = failing_gh(tmp_path, refused=["T1.02"])
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert result.returncode == 0, result.stderr
        assert len([line for line in result.stdout.splitlines() if "kept pending" in line]) == 1
        assert cached_pending(repo) == {"T1.02": "ready", "T1.03": "ready"}
        assert refused_moves(calls) == ["item-T1.02"]

    def test_a_refused_own_move_fails_as_before_and_is_recorded_pending(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, BACKLOG)
        path, _, flag = failing_gh(tmp_path)
        flag.touch()
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert result.returncode != 0
        assert THROTTLE_FREE_ERROR in result.stderr
        assert cached_pending(repo) == {"T1.01": "done"}

    @pytest.mark.parametrize("command", [["move", "--ticket", "T1.02", "--status", "running"], ["sync"]])
    def test_the_next_move_or_the_sync_brings_a_refused_own_move_up_to_date(
        self, tmp_path: Path, command: List[str]
    ) -> None:
        repo = prepare(tmp_path, BACKLOG)
        path, _, flag = failing_gh(tmp_path)
        flag.touch()
        refused = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert refused.returncode != 0
        working, calls = recording_gh(tmp_path, "working")
        result = run_script("github/board.py", repo, *command, path=working)
        assert result.returncode == 0, result.stderr
        assert "T1.01" in moved_cards(calls)
        assert cached_pending(repo) == {}
