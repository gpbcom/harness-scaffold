from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.pending.pending import PendingMove
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.move.pace.pace import WritePace
from hscaffold.module.board.move.waiting.waiting import WaitingMove
from tests.module.board.move.stand_in_tool import StandInTool


class TestWaitingMove:
    def _register(self) -> BoardRegister:
        rows = [
            ("P1", BoardItemKind.PHASE, "#1", None, []),
            ("E1.1", BoardItemKind.EPIC, "#2", "P1", []),
            ("T1.01", BoardItemKind.TICKET, "#4", "E1.1", []),
            ("T1.02", BoardItemKind.TICKET, "#5", "E1.1", ["T1.01"]),
            ("T1.03", BoardItemKind.TICKET, "#6", "E1.1", ["T1.01"]),
            ("T1.04", BoardItemKind.TICKET, "#7", "E1.1", ["T1.01", "T1.05"]),
            ("T1.05", BoardItemKind.TICKET, "#8", "E1.1", []),
            ("T1.06", BoardItemKind.TICKET, "#9", "E1.1", []),
        ]
        return BoardRegister(
            items=[
                BoardRecord(
                    roadmap_id=roadmap_id,
                    kind=kind,
                    title=f"Title of {roadmap_id}",
                    tool_id=tool_id,
                    parent=parent,
                    blocked_by=blocked_by,
                )
                for roadmap_id, kind, tool_id, parent, blocked_by in rows
            ]
        )

    def _tool(self, make_tool: Callable[..., StandInTool], adapter_id: str) -> StandInTool:
        tool = make_tool(adapter_id)
        for record in self._register().items:
            tool.add_item(
                BoardItem(
                    roadmap_id=record.roadmap_id,
                    kind=record.kind,
                    title=record.title,
                    tool_id=record.tool_id,
                    parent=record.parent,
                )
            )
        return tool

    def _record(self, roadmap_id: str) -> BoardRecord:
        record = self._register().find(roadmap_id)
        assert record is not None
        return record

    def _done(self) -> BoardCache:
        return BoardCache().moved("T1.01", TicketState.DONE)

    def _unblock(self, tool: StandInTool, console: TerminalConsole, cache: Optional[BoardCache] = None) -> BoardCache:
        move = WaitingMove(tool, console, WritePace())
        return asyncio.run(move.unblock(cache or self._done(), self._register(), self._record("T1.01")))

    def _set(self, tool: StandInTool, tool_id: str, column: Optional[TicketState], closed: bool = False) -> None:
        tool.items[tool_id] = tool.items[tool_id].model_copy(update={"column": column, "closed": closed})

    @pytest.mark.parametrize(
        ("roadmap_id", "expected"),
        [("T1.01", ["T1.02", "T1.03", "T1.04"]), ("T1.05", ["T1.04"]), ("T1.06", [])],
    )
    def test_the_waiting_tickets_are_those_blocked_by_the_ticket_in_register_order(
        self,
        make_tool: Callable[..., StandInTool],
        adapter_id: str,
        console: TerminalConsole,
        roadmap_id: str,
        expected: List[str],
    ) -> None:
        move = WaitingMove(self._tool(make_tool, adapter_id), console, WritePace())

        records = move.waiting(self._register(), roadmap_id)

        assert [record.roadmap_id for record in records] == expected

    @pytest.mark.parametrize(
        ("roadmap_id", "cache", "expected"),
        [
            ("T1.02", BoardCache().moved("T1.01", TicketState.DONE), True),
            ("T1.02", BoardCache().moved("T1.01", TicketState.DONE).moved("T1.02", TicketState.BACKLOG), True),
            ("T1.02", BoardCache(), False),
            ("T1.02", BoardCache().moved("T1.01", TicketState.RUNNING), False),
            ("T1.04", BoardCache().moved("T1.01", TicketState.DONE), False),
            ("T1.04", BoardCache().moved("T1.01", TicketState.DONE).moved("T1.05", TicketState.DONE), True),
            ("T1.02", BoardCache().moved("T1.01", TicketState.DONE).closed_item("T1.02"), False),
            ("T1.06", BoardCache().moved("T1.01", TicketState.DONE), False),
        ],
    )
    def test_a_ticket_is_ready_only_when_its_last_prerequisite_is_done(
        self,
        make_tool: Callable[..., StandInTool],
        adapter_id: str,
        console: TerminalConsole,
        roadmap_id: str,
        cache: BoardCache,
        expected: bool,
    ) -> None:
        move = WaitingMove(self._tool(make_tool, adapter_id), console, WritePace())

        assert move.ready(cache, self._record(roadmap_id)) is expected

    @pytest.mark.parametrize("state", [state for state in TicketState if state is not TicketState.BACKLOG])
    def test_a_ticket_already_ready_or_further_on_is_not_ready_again(
        self,
        make_tool: Callable[..., StandInTool],
        adapter_id: str,
        console: TerminalConsole,
        state: TicketState,
    ) -> None:
        move = WaitingMove(self._tool(make_tool, adapter_id), console, WritePace())

        assert move.ready(self._done().moved("T1.02", state), self._record("T1.02")) is False

    @pytest.mark.parametrize("column", [None, TicketState.BACKLOG])
    def test_the_tickets_whose_last_prerequisite_became_done_move_to_ready(
        self,
        make_tool: Callable[..., StandInTool],
        adapter_id: str,
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
        column: Optional[TicketState],
    ) -> None:
        tool = self._tool(make_tool, adapter_id)
        self._set(tool, "#5", column)

        result = self._unblock(tool, console)

        assert tool.calls == ["move #5 ready", "move #6 ready"]
        assert result.state_of("T1.02") == TicketState.READY
        assert result.state_of("T1.03") == TicketState.READY
        assert result.state_of("T1.04") is None
        assert result.state_of("T1.06") is None
        assert result.pending == []
        assert capsys.readouterr().out == ""

    @pytest.mark.parametrize(
        ("column", "closed"),
        [(TicketState.RUNNING, False), (TicketState.READY, False), (None, True)],
    )
    def test_a_card_a_person_moved_or_closed_by_hand_is_left_as_it_is(
        self,
        make_tool: Callable[..., StandInTool],
        adapter_id: str,
        console: TerminalConsole,
        column: Optional[TicketState],
        closed: bool,
    ) -> None:
        tool = self._tool(make_tool, adapter_id)
        self._set(tool, "#5", column, closed)

        result = self._unblock(tool, console)

        assert tool.calls == ["move #6 ready"]
        assert result.find("T1.02") is None
        assert result.pending == []
        assert tool.items["#5"].column == column

    def test_the_cache_is_unchanged_when_every_waiting_card_was_moved_by_hand(
        self, make_tool: Callable[..., StandInTool], adapter_id: str, console: TerminalConsole
    ) -> None:
        tool = self._tool(make_tool, adapter_id)
        self._set(tool, "#5", TicketState.RUNNING)
        self._set(tool, "#6", TicketState.RUNNING)

        result = self._unblock(tool, console)

        assert tool.calls == []
        assert result == self._done()

    def test_a_tool_that_cannot_move_cards_is_reported_for_each_and_the_cache_still_says_ready(
        self,
        make_tool: Callable[..., StandInTool],
        adapter_id: str,
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        tool = self._tool(make_tool, adapter_id)
        tool.degrade_moves = True

        result = self._unblock(tool, console)

        lines = capsys.readouterr().out.splitlines()
        expected = WaitingMove.DEGRADED_LINE.format(
            operation="move_item", reason="The tool cannot move items.", instead="Move the card by hand."
        )
        assert len(lines) == 2
        assert all(expected in line for line in lines)
        assert result.state_of("T1.02") == TicketState.READY
        assert result.state_of("T1.03") == TicketState.READY
        assert result.pending == []

    @pytest.mark.parametrize(
        ("switch", "cause"),
        [("unreachable", "The tool cannot be reached."), ("unauthorized", "The credential is refused.")],
    )
    def test_a_tool_that_fails_keeps_every_waiting_move_pending_and_prints_one_line(
        self,
        make_tool: Callable[..., StandInTool],
        adapter_id: str,
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
        switch: str,
        cause: str,
    ) -> None:
        tool = self._tool(make_tool, adapter_id)
        setattr(tool, switch, True)

        result = self._unblock(tool, console)

        lines = capsys.readouterr().out.splitlines()
        assert tool.calls == []
        assert result.pending == [
            PendingMove(roadmap_id="T1.02", state=TicketState.READY),
            PendingMove(roadmap_id="T1.03", state=TicketState.READY),
        ]
        assert result.state_of("T1.02") is None
        assert result.state_of("T1.03") is None
        assert len(lines) == 1
        assert WaitingMove.LINE.format(tickets="T1.02, T1.03", state="ready", cause=cause) in lines[0]

    @pytest.mark.parametrize(
        ("missing", "calls", "kept"),
        [("#5", [], ["T1.02", "T1.03"]), ("#6", ["move #5 ready"], ["T1.03"])],
    )
    def test_a_card_the_tool_refuses_stops_the_calls_and_keeps_it_and_the_later_ones_pending(
        self,
        make_tool: Callable[..., StandInTool],
        adapter_id: str,
        console: TerminalConsole,
        capsys: pytest.CaptureFixture[str],
        missing: str,
        calls: List[str],
        kept: List[str],
    ) -> None:
        tool = self._tool(make_tool, adapter_id)
        del tool.items[missing]

        result = self._unblock(tool, console)

        lines = capsys.readouterr().out.splitlines()
        cause = f"The item {missing} is not found."
        assert tool.calls == calls
        assert result.pending == [PendingMove(roadmap_id=roadmap_id, state=TicketState.READY) for roadmap_id in kept]
        assert len(lines) == 1
        assert WaitingMove.LINE.format(tickets=", ".join(kept), state="ready", cause=cause) in lines[0]

    def test_a_second_run_on_the_returned_cache_calls_the_tool_no_further(
        self, make_tool: Callable[..., StandInTool], adapter_id: str, console: TerminalConsole
    ) -> None:
        tool = self._tool(make_tool, adapter_id)
        first = self._unblock(tool, console)
        calls = list(tool.calls)

        second = self._unblock(tool, console, first)

        assert tool.calls == calls
        assert second == first
