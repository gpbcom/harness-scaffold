from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Optional, Union

import pytest

from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.assignee.assignee import TicketAssignee
from hscaffold.module.ticket.assignee.exception import SETicketAssigneeDeclined, SETicketAssigneeUnattended
from tests.module.ticket.assignee.helpers import (
    assignee,
    console,
    printed,
    write_board,
    write_harness,
)
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool


class TestTicketAssigneeGroup:
    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        folder = tmp_path / "project"
        folder.mkdir()
        write_harness(folder, ["ana", "ben"])
        write_board(folder, {"T5.01": "item-1", "T5.02": "item-2", "T5.03": "item-3"})
        return folder

    @pytest.fixture
    def home(self, tmp_path: Path) -> Path:
        folder = tmp_path / "home"
        folder.mkdir()
        return folder

    @pytest.fixture
    def host(self) -> StandInHost:
        return StandInHost("ana")

    @pytest.fixture
    def tool(self) -> StandInTool:
        return StandInTool(items={"item-1": None, "item-2": None, "item-3": "ben"}, accounts=["ana", "ben"])

    def test_every_item_is_read_before_the_first_question(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        terminal = console(["y", "y"])
        events: List[str] = []
        read_item = tool.read_item
        read_answer = terminal.read

        async def recorded_read_item(tool_id: str) -> Union[BoardItem, Degradation]:
            events.append(tool_id)
            return await read_item(tool_id)

        def recorded_question(question: str) -> Optional[str]:
            events.append("question")
            return read_answer(question)

        monkeypatch.setattr(tool, "read_item", recorded_read_item)
        monkeypatch.setattr(terminal, "read", recorded_question)

        asyncio.run(assignee(root, home, host, tool, terminal).ensure(["T5.01", "T5.02", "T5.03"]))

        assert {"item-1", "item-2", "item-3"} <= set(events[: events.index("question")])

    def test_the_unassigned_tickets_of_a_group_are_claimed_after_one_confirmation(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        terminal = console(["y", "y"])
        claimer = assignee(root, home, host, tool, terminal)

        result = asyncio.run(claimer.ensure(["T5.02", "T5.03", "T5.01"]))

        output = printed(terminal)
        assert result == ["T5.02", "T5.01"]
        assert output.count(TicketAssignee.LEAVE_QUESTION.format(ticket="T5.03", holder="ben")) == 1
        assert TicketAssignee.CONFIRM_QUESTION.format(tickets="T5.02, T5.01", login="ana") in output
        assert output.count("will be assigned to you") == 1
        assert sorted(tool.assigns) == [("item-1", "ana"), ("item-2", "ana")]

    def test_the_ticket_of_another_person_is_left_to_them_and_named(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        terminal = console(["y", "y"])
        claimer = assignee(root, home, host, tool, terminal)

        asyncio.run(claimer.ensure(["T5.01", "T5.02", "T5.03"]))

        assert claimer.others == {"T5.03": "ben"}
        assert TicketAssignee.LEFT_LINE.format(ticket="T5.03", holder="ben") in printed(terminal)
        assert tool.unassigns == []

    def test_the_question_names_only_the_unassigned_ticket_of_a_mixed_group(
        self, root: Path, home: Path, host: StandInHost
    ) -> None:
        tool = StandInTool(items={"item-1": "ana", "item-2": None}, accounts=["ana", "ben"])
        terminal = console(["y"])

        result = asyncio.run(assignee(root, home, host, tool, terminal).ensure(["T5.01", "T5.02"]))

        output = printed(terminal)
        assert result == ["T5.01", "T5.02"]
        assert TicketAssignee.CONFIRM_QUESTION.format(tickets="T5.02", login="ana") in output
        assert "T5.01, T5.02" not in output
        assert tool.assigns == [("item-2", "ana")]

    def test_a_no_to_the_one_confirmation_assigns_none_of_the_tickets(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        claimer = assignee(root, home, host, tool, console(["n"]))

        with pytest.raises(SETicketAssigneeDeclined):
            asyncio.run(claimer.ensure(["T5.01", "T5.02"]))

        assert tool.assigns == []
        assert ClaimFile(root).read().claims == []

    def test_a_group_with_no_terminal_is_refused_before_any_assign(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        claimer = assignee(root, home, host, tool, console([], interactive=False))

        with pytest.raises(SETicketAssigneeUnattended):
            asyncio.run(claimer.ensure(["T5.01", "T5.02"]))

        assert tool.assigns == []
        assert ClaimFile(root).read().claims == []
