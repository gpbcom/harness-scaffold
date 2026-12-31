from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.pending.pending import PendingMove
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.move.replay.replay import PendingReplay
from tests.module.board.move.stand_in_tool import StandInTool


class TestPendingReplay:
    def test_a_pending_move_is_replayed_and_leaves_the_queue(self, root: Path, tool: StandInTool) -> None:
        cache = BoardCache().queued("T1.02", TicketState.PLANNED)

        result = asyncio.run(PendingReplay(tool).replay(cache, BoardFile(root).read(), skip="T1.01"))

        assert tool.calls == ["move #5 planned"]
        assert result.pending == []
        assert result.state_of("T1.02") == TicketState.PLANNED

    def test_a_pending_move_that_fails_again_is_kept_and_nothing_is_printed(
        self, root: Path, tool: StandInTool, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool.unreachable = True
        cache = BoardCache().queued("T1.02", TicketState.PLANNED)

        result = asyncio.run(PendingReplay(tool).replay(cache, BoardFile(root).read(), skip="T1.01"))

        assert result.pending == [PendingMove(roadmap_id="T1.02", state=TicketState.PLANNED)]
        assert result.state_of("T1.02") is None
        assert capsys.readouterr() == ("", "")

    def test_the_pending_move_of_the_skipped_id_is_left_alone(self, root: Path, tool: StandInTool) -> None:
        cache = BoardCache().queued("T1.01", TicketState.PLANNED)

        result = asyncio.run(PendingReplay(tool).replay(cache, BoardFile(root).read(), skip="T1.01"))

        assert tool.calls == []
        assert result.pending == cache.pending

    def test_a_pending_move_of_an_id_without_an_item_is_dropped(self, root: Path, tool: StandInTool) -> None:
        cache = BoardCache().queued("T9.99", TicketState.PLANNED)

        result = asyncio.run(PendingReplay(tool).replay(cache, BoardFile(root).read(), skip="T1.01"))

        assert tool.calls == []
        assert result.pending == []
