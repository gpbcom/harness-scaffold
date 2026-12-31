from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind
from hscaffold.module.board.board.creation.creation import BoardCreation
from hscaffold.module.board.board.file.file import BoardFile
from tests.module.board.board.creation.stand_in_tool import StandInTool


class TestBoardCreation:
    def test_a_run_creates_the_eleven_items_and_records_them(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        asyncio.run(BoardCreation(root, console=console, adapter=tool).create())

        register = BoardFile(root).read()
        assert len(tool.items) == 11
        assert len(register.items) == 11
        for roadmap_id, item in tool.items.items():
            record = register.find(roadmap_id)
            assert record is not None
            assert record.tool_id == item.tool_id

    def test_each_ticket_is_linked_to_its_epic_and_each_epic_to_its_phase(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        asyncio.run(BoardCreation(root, console=console, adapter=tool).create())

        parents = {"T1.01": "E1.1", "T1.02": "E1.1", "T1.03": "E1.2", "T1.04": "E1.2", "T2.01": "E2.1",
                   "T2.02": "E2.1", "E1.1": "P1", "E1.2": "P1", "E2.1": "P2"}  # fmt: skip
        for child, parent in parents.items():
            link = (LinkKind.PARENT, tool.items[child].tool_id, tool.items[parent].tool_id)
            assert link in tool.links

    def test_every_prerequisite_is_linked_even_when_it_is_created_after_its_ticket(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        asyncio.run(BoardCreation(root, console=console, adapter=tool).create())

        blocked = {"T1.02": ["T1.01"], "T1.03": ["T1.04"], "T2.01": ["T1.02", "T1.04"], "T2.02": ["T2.01"]}
        for ticket, blockers in blocked.items():
            for blocker in blockers:
                link = (LinkKind.BLOCKED_BY, tool.items[ticket].tool_id, tool.items[blocker].tool_id)
                assert link in tool.links
        assert len([link for link in tool.links if link[0] == LinkKind.BLOCKED_BY]) == 5

    def test_a_second_run_creates_nothing_and_counts_the_eleven_already_there(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        asyncio.run(BoardCreation(root, console=console, adapter=tool).create())
        before = tool.writes.count("create_item")

        second = BoardCreation(root, console=console, adapter=tool)
        asyncio.run(second.create())

        assert tool.writes.count("create_item") == before
        assert second.created == 0
        assert second.existing == 11

    def test_phases_are_created_before_epics_and_epics_before_tickets(
        self, root: Path, tool: StandInTool, console: TerminalConsole
    ) -> None:
        asyncio.run(BoardCreation(root, console=console, adapter=tool).create())

        kinds = [item.kind for item in tool.items.values()]
        assert kinds == [BoardItemKind.PHASE] * 2 + [BoardItemKind.EPIC] * 3 + [BoardItemKind.TICKET] * 6
