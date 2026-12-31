from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.board.move.closing.closing import BoardClosing
from tests.module.board.move.stand_in_tool import StandInTool


class TestBoardClosing:
    def test_the_ticket_is_closed(self, root: Path, tool: StandInTool, console: TerminalConsole) -> None:
        register = BoardFile(root).read()
        cache = BoardCache().moved("T1.01", TicketState.DONE)

        record = register.find("T1.01")
        assert record is not None
        result = asyncio.run(BoardClosing(tool, console).close(cache, register, record))

        assert tool.calls == ["close #4"]
        assert result.is_closed("T1.01")
        assert not result.is_closed("E1.1")

    def test_the_epic_is_closed_when_all_its_tickets_are_and_the_phase_stays_open(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        register = BoardFile(root).read()
        cache = BoardCache().closed_item("T1.02")

        record = register.find("T1.01")
        assert record is not None
        result = asyncio.run(BoardClosing(tool, console).close(cache, register, record))

        assert tool.calls == ["close #4", "close #2"]
        assert result.is_closed("E1.1")
        assert not result.is_closed("P1")

    def test_the_epic_then_the_phase_then_its_milestone_are_closed(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        register = BoardFile(root).read()
        cache = BoardCache().closed_item("T1.02").closed_item("T1.03").closed_item("E1.2")

        record = register.find("T1.01")
        assert record is not None
        result = asyncio.run(BoardClosing(tool, console).close(cache, register, record))

        assert tool.calls == ["close #4", "close #2", "close #1", "close-milestone P1"]
        assert result.is_closed("E1.1")
        assert result.is_closed("P1")

    def test_a_refused_close_stops_the_closing_and_leaves_the_item_done_and_open(
        self, root: Path, tool: StandInTool, console: TerminalConsole, capsys: pytest.CaptureFixture[str]
    ) -> None:
        register = BoardFile(root).read()
        cache = BoardCache().moved("T1.01", TicketState.DONE).closed_item("T1.02")
        tool.refuse_close = True

        record = register.find("T1.01")
        assert record is not None
        result = asyncio.run(BoardClosing(tool, console).close(cache, register, record))

        lines = capsys.readouterr().out.splitlines()
        assert len(lines) == 1
        assert "T1.01 cannot be closed: The tool refuses to close it. It stays Done." in lines[0]
        assert tool.calls == []
        assert not result.is_closed("T1.01")
        assert not result.is_closed("E1.1")
        assert result.state_of("T1.01") == TicketState.DONE

    def test_an_item_already_closed_is_not_closed_again(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        register = BoardFile(root).read()
        cache = BoardCache().closed_item("T1.01").closed_item("T1.02").closed_item("E1.1")

        record = register.find("T1.01")
        assert record is not None
        asyncio.run(BoardClosing(tool, console).close(cache, register, record))

        assert tool.calls == []
