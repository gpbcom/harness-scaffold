from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.github.board.commands.board_command import BoardCommand
from bootstrap_harness.github.board.state.board_lock import BoardLock
from tests.harness.board.unblocking.helpers import card_moves, prepare, recording_gh


class TestBoardLock:
    @pytest.fixture
    def board(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        repo = prepare(tmp_path)
        path, _ = recording_gh(tmp_path)
        monkeypatch.setenv("HS_BOARD_PAUSE_S", "0")
        monkeypatch.setenv("HS_CLOSED_ISSUES", "")
        monkeypatch.setenv("HS_REPOSITORY", str(repo))
        monkeypatch.setenv("PATH", path, prepend=":")
        monkeypatch.setattr(BoardCommand, "WAIT_LIMIT_S", 0.0)
        return repo

    def test_a_sync_changes_nothing_while_another_command_writes_the_board(self, board: Path, tmp_path: Path) -> None:
        with BoardLock().held(board, "another board.py"):
            assert BoardCommand().handle(["sync"]) == 1
        assert card_moves(tmp_path / "bin.log") == []
        assert BoardCommand().handle(["sync"]) == 0
        assert card_moves(tmp_path / "bin.log")

    def test_a_move_goes_on_when_the_board_is_not_freed(self, board: Path, tmp_path: Path) -> None:
        with BoardLock().held(board, "another board.py"):
            assert BoardCommand().handle(["move", "--ticket", "T0.02", "--status", "running"]) == 0
        assert ("T0.02", "running") in card_moves(tmp_path / "bin.log")
