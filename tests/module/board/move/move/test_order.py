from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.board.move.enums import BoardMoveOutcome, TicketStep
from hscaffold.module.board.move.move import BoardMove
from tests.module.board.move.stand_in_tool import StandInTool


class TestOrder:
    def test_the_card_goes_through_planned_running_in_review_and_done_in_that_order(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        move = BoardMove(root, console=console, adapter=tool)
        steps = [TicketStep.PLAN_WRITTEN, TicketStep.RUN_STARTED, TicketStep.PULL_REQUEST_OPEN, TicketStep.MERGED]

        outcomes = [asyncio.run(move.step("T1.01", step)) for step in steps]

        assert outcomes == [BoardMoveOutcome.MOVED] * 4
        assert [call for call in tool.calls if call.startswith("move #4 ")] == [
            "move #4 planned",
            "move #4 running",
            "move #4 in-review",
            "move #4 done",
        ]

    def test_the_assignee_of_the_claimed_ticket_is_the_same_after_every_move(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        move = BoardMove(root, console=console, adapter=tool)
        claimed = tool.items["#4"].assignee

        for step in [TicketStep.PLAN_WRITTEN, TicketStep.RUN_STARTED, TicketStep.PULL_REQUEST_OPEN, TicketStep.MERGED]:
            asyncio.run(move.step("T1.01", step))
            assert tool.items["#4"].assignee == claimed

        assert claimed is not None
        assert not [call for call in tool.calls if call.startswith(("assign ", "unassign "))]

    def test_a_second_step_with_the_same_step_makes_no_call(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        move = BoardMove(root, console=console, adapter=tool)

        for step in [TicketStep.PLAN_WRITTEN, TicketStep.RUN_STARTED, TicketStep.PULL_REQUEST_OPEN, TicketStep.MERGED]:
            asyncio.run(move.step("T1.01", step))
            calls = list(tool.calls)

            assert asyncio.run(move.step("T1.01", step)) == BoardMoveOutcome.UNCHANGED
            assert tool.calls == calls
