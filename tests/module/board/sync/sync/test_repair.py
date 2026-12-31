from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.move import BoardMove
from hscaffold.module.board.sync.sync import BoardSync
from tests.module.board.move.conftest import ADAPTER_IDS
from tests.module.board.move.stand_in_tool import StandInTool


@pytest.mark.parametrize("adapter_id", ADAPTER_IDS)
class TestRepair:
    def test_a_card_moved_by_hand_returns_to_the_column_the_repository_gives(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        tool.items["#7"] = tool.items["#7"].model_copy(update={"column": TicketState.RUNNING})
        assignee = tool.items["#7"].assignee

        outcome = asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        assert outcome == ExitCode.SUCCESS
        assert tool.calls == ["move #7 ready"]
        assert tool.items["#7"].assignee == assignee
        assert BoardCacheFile(root).read().state_of("T1.04") == TicketState.READY

    def test_one_sync_moves_every_card_of_a_new_board_to_its_column(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        for tool_id, item in list(tool.items.items()):
            tool.items[tool_id] = item.model_copy(update={"column": TicketState.BACKLOG, "closed": False})

        outcome = asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        moves = sorted(call for call in tool.calls if call.startswith("move "))
        assert outcome == ExitCode.SUCCESS
        assert moves == [
            "move #1 running",
            "move #2 running",
            "move #3 ready",
            "move #4 done",
            "move #5 in-review",
            "move #6 planned",
            "move #7 ready",
        ]
        assert [call for call in tool.calls if not call.startswith("move ")] == ["close #4"]

    def test_a_move_missed_while_the_tool_was_down_is_made_once_it_answers(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        tool.items["#4"] = tool.items["#4"].model_copy(update={"column": TicketState.IN_REVIEW, "closed": False})
        tool.unreachable = True
        asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.01", TicketState.DONE))
        tool.unreachable = False

        outcome = asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        assert outcome == ExitCode.SUCCESS
        assert tool.items["#4"].column == TicketState.DONE
        assert tool.items["#4"].closed
        assert BoardCacheFile(root).read().pending == []

    def test_an_in_review_move_queued_over_a_running_card_is_made_once_the_tool_answers(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        tool.items["#5"] = tool.items["#5"].model_copy(update={"column": TicketState.RUNNING})
        BoardCacheFile(root).write(BoardCache().moved("T1.02", TicketState.RUNNING))
        tool.unreachable = True
        asyncio.run(BoardMove(root, console=console, adapter=tool).move("T1.02", TicketState.IN_REVIEW))
        tool.unreachable = False
        assert [move.roadmap_id for move in BoardCacheFile(root).read().pending] == ["T1.02"]

        outcome = asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        assert outcome == ExitCode.SUCCESS
        assert tool.items["#5"].column == TicketState.IN_REVIEW
        assert BoardCacheFile(root).read().pending == []

    def test_a_column_the_tool_lacks_gets_no_card_and_one_line_names_it(
        self,
        adapter_id: str,
        make_root: Callable[..., Path],
        tool: StandInTool,
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        root = make_root(adapter_id, columns={"ready": "Up next"})
        tool.missing = [TicketState.READY]
        tool.items["#7"] = tool.items["#7"].model_copy(update={"column": TicketState.RUNNING})

        outcome = asyncio.run(BoardSync(root, console=console, adapter=tool).sync())

        lines = [line for line in capsys.readouterr().out.splitlines() if "Up next" in line]
        assert outcome == ExitCode.SUCCESS
        assert not [call for call in tool.calls if call.endswith(" ready")]
        assert len(lines) == 1
        assert "ready" in lines[0]
