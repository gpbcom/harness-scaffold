from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.board.unblocking.helpers import board_columns, card_moves, moved_cards, prepare, recording_gh
from tests.harness.roadmap_gantt.helpers import git, run_script


class TestUnblockingMoves:
    @pytest.fixture(autouse=True)
    def fast_and_offline(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HS_BOARD_PAUSE_S", "0")
        monkeypatch.setenv("HS_CLOSED_ISSUES", "")

    def test_a_done_move_brings_the_tickets_that_waited_only_on_it_to_ready(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {"T1.02": "backlog", "T1.03": "backlog"})
        path, calls = recording_gh(tmp_path)
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert result.returncode == 0, result.stderr
        assert ("T1.01", "done") in card_moves(calls)
        assert ("T1.02", "ready") in card_moves(calls)
        assert ("T1.03", "ready") in card_moves(calls)
        columns = board_columns(repo)
        assert columns["T1.02"] == "ready"
        assert columns["T1.03"] == "ready"

    def test_a_ticket_that_also_waits_on_a_ticket_not_done_stays_in_backlog(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {"T1.02": "backlog", "T1.03": "backlog"}, deps={"T1.03": ["T1.01", "T0.02"]})
        path, calls = recording_gh(tmp_path)
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert result.returncode == 0, result.stderr
        assert ("T1.02", "ready") in card_moves(calls)
        assert "T1.03" not in moved_cards(calls)

    def test_a_done_move_of_a_ticket_nothing_waits_on_moves_only_its_epic_and_phase_besides(
        self, tmp_path: Path
    ) -> None:
        repo = prepare(tmp_path, {})
        path, calls = recording_gh(tmp_path)
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.02", "--status", "done", path=path)
        assert result.returncode == 0, result.stderr
        assert sorted(moved_cards(calls)) == ["E1.1", "P1", "T1.02"]

    def test_a_move_that_is_not_done_moves_no_dependent(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {"T1.02": "backlog", "T1.03": "backlog"})
        path, calls = recording_gh(tmp_path)
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "running", path=path)
        assert result.returncode == 0, result.stderr
        assert "T1.01" in moved_cards(calls)
        assert "T1.02" not in moved_cards(calls)
        assert "T1.03" not in moved_cards(calls)

    def test_without_a_project_no_call_is_made_and_nothing_is_reported_as_an_error(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {"T1.02": "backlog", "T1.03": "backlog"})
        state_file = repo / ".claude" / "github.json"
        state = json.loads(state_file.read_text(encoding="utf-8"))
        del state["project"]
        state_file.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        path, calls = recording_gh(tmp_path)
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert result.returncode == 0, result.stderr
        assert "ERROR" not in result.stderr
        assert not calls.exists()

    def test_a_move_that_unblocks_tickets_changes_no_tracked_file(self, tmp_path: Path) -> None:
        repo = prepare(tmp_path, {"T1.02": "backlog", "T1.03": "backlog"})
        state_file = repo / ".claude" / "github.json"
        before = state_file.read_bytes()
        path, calls = recording_gh(tmp_path)
        result = run_script("github/board.py", repo, "move", "--ticket", "T1.01", "--status", "done", path=path)
        assert result.returncode == 0, result.stderr
        assert ("T1.02", "ready") in card_moves(calls)
        assert state_file.read_bytes() == before
        assert git(repo, "status", "--porcelain") == ""
