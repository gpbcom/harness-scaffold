from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.board.unblocking.helpers import (
    board_columns,
    card_moves,
    merge_ticket,
    moved_cards,
    prepare,
    recording_gh,
)
from tests.harness.roadmap_gantt.helpers import run_script


class TestUnblockingRepair:
    @pytest.fixture(autouse=True)
    def fast_and_offline(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HS_BOARD_PAUSE_S", "0")
        monkeypatch.setenv("HS_CLOSED_ISSUES", "")

    def test_a_card_moved_by_hand_to_another_column_is_left_as_it_is(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {"T1.02": "running", "T1.03": "planned"})
        path, calls = recording_gh(tmp_path)
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert result.returncode == 0, result.stderr
        assert "T1.01" in moved_cards(calls)
        assert "T1.02" not in moved_cards(calls)
        assert "T1.03" not in moved_cards(calls)

    def test_a_missed_move_is_not_made_by_an_unrelated_move_and_the_sync_repairs_it(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {"T1.02": "backlog", "T1.03": "backlog"})
        merge_ticket(repo, "T1.01")
        path, calls = recording_gh(tmp_path)
        unrelated = run_script("github/board.py", repo, "move", "--ticket", "T0.02", "--status", "running", path=path)
        assert unrelated.returncode == 0, unrelated.stderr
        assert "T0.02" in moved_cards(calls)
        assert "T1.02" not in moved_cards(calls)
        assert "T1.03" not in moved_cards(calls)
        synced = run_script("github/board.py", repo, "sync", path=path)
        assert synced.returncode == 0, synced.stderr
        assert ("T1.02", "ready") in card_moves(calls)
        assert ("T1.03", "ready") in card_moves(calls)
        assert board_columns(repo)["T1.02"] == "ready"

    def test_a_move_never_shows_another_card_in_a_column_github_does_not_hold(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {"T1.01": "review", "T1.02": "backlog"})
        merge_ticket(repo, "T1.01")
        path, calls = recording_gh(tmp_path)
        moved = run_script("github/board.py", repo, "move", "--ticket", "T0.02", "--status", "running", path=path)
        assert moved.returncode == 0, moved.stderr
        assert "T1.01" not in moved_cards(calls)
        assert board_columns(repo)["T1.01"] == "review"
        assert board_columns(repo)["T1.02"] == "backlog"
        assert board_columns(repo)["T0.02"] == "running"
