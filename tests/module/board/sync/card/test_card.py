from __future__ import annotations

# Standard library imports
import asyncio
from time import monotonic
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolColumnError
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.pending.pending import PendingMove
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.move.pace.pace import WritePace
from hscaffold.module.board.sync.card.card import CardAlignment
from tests.module.board.move.stand_in_tool import StandInTool


class TestCardAlignment:
    ROWS: ClassVar[List[Tuple[str, BoardItemKind, str, Optional[str]]]] = [
        ("P1", BoardItemKind.PHASE, "#1", None),
        ("E1.1", BoardItemKind.EPIC, "#2", "P1"),
        ("T1.01", BoardItemKind.TICKET, "#3", "E1.1"),
        ("T1.02", BoardItemKind.TICKET, "#4", "E1.1"),
        ("T1.03", BoardItemKind.TICKET, "#5", "E1.1"),
    ]
    TARGETS: ClassVar[Dict[str, TicketState]] = {
        "P1": TicketState.RUNNING,
        "E1.1": TicketState.RUNNING,
        "T1.01": TicketState.RUNNING,
        "T1.02": TicketState.READY,
        "T1.03": TicketState.DONE,
    }
    MAPPING: ClassVar[ColumnMapping] = ColumnMapping(
        backlog="Backlog",
        ready="Ready",
        planned="Planned",
        running="Running",
        in_review="In review",
        done="Done",
    )

    def _register(self) -> BoardRegister:
        records = [
            BoardRecord(
                roadmap_id=roadmap_id,
                kind=kind,
                title=f"Title of {roadmap_id}",
                tool_id=tool_id,
                parent=parent,
            )
            for roadmap_id, kind, tool_id, parent in self.ROWS
        ]
        return BoardRegister(items=records)

    def _target(self, targets: Dict[str, TicketState]) -> BoardCache:
        cache = BoardCache()
        for roadmap_id, state in targets.items():
            cache = cache.moved(roadmap_id, state)
        return cache

    def _tool(self, columns: Dict[str, Optional[TicketState]], closed: Tuple[str, ...] = ()) -> StandInTool:
        """Build a tool whose cards are in their target column, but for those ``columns`` puts elsewhere."""
        tool = StandInTool()
        for roadmap_id, kind, tool_id, parent in self.ROWS:
            tool.add_item(
                BoardItem(
                    roadmap_id=roadmap_id,
                    kind=kind,
                    title=f"Title of {roadmap_id}",
                    tool_id=tool_id,
                    parent=parent,
                    column=columns.get(roadmap_id, self.TARGETS[roadmap_id]),
                    closed=roadmap_id in closed,
                )
            )
        return tool

    def _alignment(self, tool: StandInTool, dry_run: bool = False, pace: Optional[WritePace] = None) -> CardAlignment:
        return CardAlignment(
            adapter=tool,
            console=TerminalConsole(),
            pace=pace if pace else WritePace(),
            mapping=self.MAPPING,
            dry_run=dry_run,
        )

    def test_a_card_whose_column_differs_is_moved(self, capsys: pytest.CaptureFixture[str]) -> None:
        tool = self._tool({"T1.02": TicketState.BACKLOG})
        alignment = self._alignment(tool)

        cache = asyncio.run(
            alignment.align(
                BoardCache(), self._register(), asyncio.run(tool.list_items()), self._target(self.TARGETS), []
            )
        )

        lines = capsys.readouterr().out.splitlines()
        assert tool.calls == ["move #4 ready"]
        assert cache.state_of("T1.02") == TicketState.READY
        assert alignment.moved == 1
        assert alignment.queued == 0
        assert len(lines) == 1
        assert "T1.02" in lines[0]
        assert "backlog" in lines[0].lower()
        assert "ready" in lines[0].lower()

    def test_a_card_already_in_its_target_column_is_recorded_without_a_call(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool = self._tool({})
        alignment = self._alignment(tool)

        cache = asyncio.run(
            alignment.align(
                BoardCache(), self._register(), asyncio.run(tool.list_items()), self._target(self.TARGETS), []
            )
        )

        assert capsys.readouterr().out == ""
        assert tool.calls == []
        assert alignment.moved == 0
        assert {roadmap_id: cache.state_of(roadmap_id) for roadmap_id in self.TARGETS} == self.TARGETS

    @pytest.mark.parametrize("column", [TicketState.BACKLOG, TicketState.READY])
    def test_a_closed_item_is_never_written(self, column: TicketState) -> None:
        tool = self._tool({"T1.02": column}, closed=("T1.02",))
        alignment = self._alignment(tool)

        cache = asyncio.run(
            alignment.align(
                BoardCache(), self._register(), asyncio.run(tool.list_items()), self._target(self.TARGETS), []
            )
        )

        assert tool.calls == []
        assert alignment.moved == 0
        assert cache.is_closed("T1.02")
        if column == TicketState.READY:
            assert cache.state_of("T1.02") == TicketState.READY

    def test_a_target_whose_column_is_missing_is_not_moved_and_names_the_state_and_the_column(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool = self._tool({"T1.02": TicketState.BACKLOG})
        alignment = self._alignment(tool)

        cache = asyncio.run(
            alignment.align(
                BoardCache(),
                self._register(),
                asyncio.run(tool.list_items()),
                self._target(self.TARGETS),
                [TicketState.READY],
            )
        )

        lines = capsys.readouterr().out.splitlines()
        assert tool.calls == []
        assert alignment.moved == 0
        assert cache.find("T1.02") is None
        assert cache.pending == []
        assert len(lines) == 1
        assert "to ready" in lines[0]
        assert "'Ready'" in lines[0]

    def test_a_move_the_tool_refuses_for_its_column_is_not_recorded(
        self, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool = self._tool({"T1.02": TicketState.BACKLOG})

        async def refuse(tool_id: str, state: TicketState) -> BoardItem:
            raise SEProjectToolColumnError(tool.ID, "move_item", "The column is not found.", "Check the columns.")

        monkeypatch.setattr(tool, "move_item", refuse)
        alignment = self._alignment(tool)

        cache = asyncio.run(
            alignment.align(
                BoardCache(), self._register(), asyncio.run(tool.list_items()), self._target(self.TARGETS), []
            )
        )

        lines = capsys.readouterr().out.splitlines()
        assert alignment.moved == 0
        assert alignment.queued == 0
        assert cache.find("T1.02") is None
        assert cache.state_of("T1.03") == TicketState.DONE
        assert len(lines) == 1
        assert "'Ready'" in lines[0]

    def test_a_dry_run_says_each_move_and_makes_none(self, capsys: pytest.CaptureFixture[str]) -> None:
        tool = self._tool({"T1.01": TicketState.BACKLOG, "T1.02": TicketState.BACKLOG})
        pace = WritePace(writes_per_minute=600)
        alignment = self._alignment(tool, dry_run=True, pace=pace)

        cache = asyncio.run(
            alignment.align(
                BoardCache(), self._register(), asyncio.run(tool.list_items()), self._target(self.TARGETS), []
            )
        )

        lines = capsys.readouterr().out.splitlines()
        assert tool.calls == []
        assert pace.last_write_s is None
        assert alignment.moved == 2
        assert cache.find("T1.01") is None
        assert cache.find("T1.02") is None
        assert len(lines) == 2
        assert "Would move T1.01" in lines[0]
        assert "Would move T1.02" in lines[1]

    def test_an_item_that_is_not_listed_is_read_and_an_unknown_one_is_skipped(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool = self._tool({"T1.01": TicketState.BACKLOG, "T1.02": TicketState.BACKLOG, "T1.03": TicketState.BACKLOG})
        items = [item for item in asyncio.run(tool.list_items()) if item.tool_id not in ("#3", "#4")]
        del tool.items["#4"]
        alignment = self._alignment(tool)

        cache = asyncio.run(alignment.align(BoardCache(), self._register(), items, self._target(self.TARGETS), []))

        lines = capsys.readouterr().out.splitlines()
        missing = [line for line in lines if "not on stand-in" in line]
        assert tool.calls == ["move #3 running", "move #5 done"]
        assert alignment.moved == 2
        assert cache.find("T1.02") is None
        assert len(missing) == 1
        assert "T1.02" in missing[0]

    @pytest.mark.parametrize("switch", ["unreachable", "unauthorized"])
    def test_a_tool_that_fails_keeps_every_differing_card_pending_in_order(
        self, switch: str, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool = self._tool({"E1.1": TicketState.BACKLOG, "T1.02": TicketState.BACKLOG})
        items = asyncio.run(tool.list_items())
        setattr(tool, switch, True)
        alignment = self._alignment(tool)

        cache = asyncio.run(alignment.align(BoardCache(), self._register(), items, self._target(self.TARGETS), []))

        lines = capsys.readouterr().out.splitlines()
        assert tool.calls == []
        assert cache.pending == [
            PendingMove(roadmap_id="E1.1", state=TicketState.RUNNING),
            PendingMove(roadmap_id="T1.02", state=TicketState.READY),
        ]
        assert alignment.queued == 2
        assert alignment.moved == 0
        assert cache.state_of("P1") == TicketState.RUNNING
        assert cache.state_of("T1.01") == TicketState.RUNNING
        assert cache.state_of("T1.03") == TicketState.DONE
        assert len(lines) == 1
        assert "E1.1, T1.02" in lines[0]

    def test_a_tool_that_cannot_read_an_unlisted_item_keeps_it_and_the_later_ones_pending(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool = self._tool({"T1.02": TicketState.BACKLOG})
        items = [item for item in asyncio.run(tool.list_items()) if item.tool_id != "#3"]
        tool.unreachable = True
        alignment = self._alignment(tool)

        cache = asyncio.run(alignment.align(BoardCache(), self._register(), items, self._target(self.TARGETS), []))

        lines = capsys.readouterr().out.splitlines()
        assert tool.calls == []
        assert [move.roadmap_id for move in cache.pending] == ["T1.01", "T1.02"]
        assert alignment.queued == 2
        assert len(lines) == 1
        assert "T1.01, T1.02" in lines[0]

    def test_a_degraded_move_is_said_and_the_cache_still_gives_the_target(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        tool = self._tool({"T1.02": TicketState.BACKLOG})
        tool.degrade_moves = True
        alignment = self._alignment(tool)

        cache = asyncio.run(
            alignment.align(
                BoardCache(), self._register(), asyncio.run(tool.list_items()), self._target(self.TARGETS), []
            )
        )

        lines = capsys.readouterr().out.splitlines()
        assert cache.state_of("T1.02") == TicketState.READY
        assert alignment.moved == 1
        assert len(lines) == 1
        assert "move_item: The tool cannot move items. Instead: Move the card by hand." in lines[0]

    def test_the_moves_are_paced(self) -> None:
        tool = self._tool({"T1.01": TicketState.BACKLOG, "T1.02": TicketState.BACKLOG, "T1.03": TicketState.BACKLOG})
        pace = WritePace(writes_per_minute=600)
        alignment = self._alignment(tool, pace=pace)
        items = asyncio.run(tool.list_items())
        started_s = monotonic()

        asyncio.run(alignment.align(BoardCache(), self._register(), items, self._target(self.TARGETS), []))

        assert monotonic() - started_s >= 0.2 - 0.04
        assert len(tool.calls) == 3
        assert pace.last_write_s is not None

    def test_the_closable_records_are_the_open_ones_whose_target_is_done(self) -> None:
        tool = self._tool({})
        tool.unreachable = True
        alignment = self._alignment(tool)
        targets = {**self.TARGETS, "E1.1": TicketState.DONE, "T1.01": TicketState.DONE, "T1.02": TicketState.DONE}
        cache = BoardCache().closed_item("T1.01").closed_item("P1")

        records = alignment.closable(cache, self._register(), self._target(targets))

        assert [record.roadmap_id for record in records] == ["E1.1", "T1.02", "T1.03"]
        assert tool.calls == []

    def test_a_second_alignment_on_the_items_the_first_left_makes_no_call(self) -> None:
        tool = self._tool({"T1.01": TicketState.BACKLOG, "T1.02": None}, closed=("T1.03",))
        alignment = self._alignment(tool)
        register = self._register()
        target = self._target(self.TARGETS)
        cache = asyncio.run(alignment.align(BoardCache(), register, asyncio.run(tool.list_items()), target, []))
        calls = list(tool.calls)

        asyncio.run(alignment.align(cache, register, asyncio.run(tool.list_items()), target, []))

        assert calls == ["move #3 running", "move #4 ready"]
        assert tool.calls == calls
        assert alignment.moved == 0
