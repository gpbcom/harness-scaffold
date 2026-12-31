from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.move.enums import BoardMoveOutcome
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.move import BoardMove
from tests.module.board.move.move.waiting.stand_in_paced import StandInPacedTool


class TestReady:
    def test_a_done_ticket_makes_the_tickets_that_waited_only_on_it_ready_in_the_same_move(
        self, root: Path, tool: StandInPacedTool, console: TerminalConsole
    ) -> None:
        outcome = asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.DONE))

        cache = BoardCacheFile(root).read()
        assert outcome == BoardMoveOutcome.MOVED
        for roadmap_id in ("T1.02", "T1.03"):
            assert tool.moves_of(roadmap_id) == [f"move {tool.tool_id(roadmap_id)} ready"]
            assert cache.state_of(roadmap_id) == TicketState.READY

    def test_a_ticket_still_waiting_on_another_one_and_an_unrelated_one_are_not_moved(
        self, root: Path, tool: StandInPacedTool, console: TerminalConsole
    ) -> None:
        asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.DONE))

        cache = BoardCacheFile(root).read()
        assert cache.state_of("T1.02") == TicketState.READY
        assert cache.state_of("T1.04") in (None, TicketState.BACKLOG)
        assert tool.moves_of("T1.04") == []
        assert tool.moves_of("T1.06") == []

    def test_a_waiting_card_moved_by_hand_on_the_tool_is_left_as_it_is(
        self, root: Path, tool: StandInPacedTool, console: TerminalConsole
    ) -> None:
        tool_id = tool.tool_id("T1.02")
        tool.items[tool_id] = tool.items[tool_id].model_copy(update={"column": TicketState.RUNNING})

        asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.DONE))

        assert tool.moves_of("T1.03") == [f"move {tool.tool_id('T1.03')} ready"]
        assert tool.moves_of("T1.02") == []
        assert tool.items[tool_id].column == TicketState.RUNNING
