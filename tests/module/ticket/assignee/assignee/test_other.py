from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.assignee.assignee import TicketAssignee
from hscaffold.module.ticket.assignee.exception import SETicketAssigneeHeld
from tests.core.runnable.executor.stand_in_executor import StandInExecutor
from tests.module.ticket.assignee.helpers import assignee, console, printed
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool


class TestTicketAssigneeOther:
    @pytest.mark.parametrize("answer", ["y", "n", ""])
    def test_a_ticket_of_another_person_is_left_to_them_whatever_the_answer(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool, answer: str
    ) -> None:
        tool.items["item-98"] = "ben"
        screen = console([answer])
        subject = assignee(root, home, host, tool, screen)

        result = asyncio.run(subject.ensure(["T9.98"]))

        assert result == []
        assert subject.others == {"T9.98": "ben"}
        assert subject.assigned == []
        assert subject.kept == []
        assert TicketAssignee.LEAVE_QUESTION.format(ticket="T9.98", holder="ben") in printed(screen)
        assert TicketAssignee.LEFT_LINE.format(ticket="T9.98", holder="ben") in printed(screen)
        assert tool.assigns == []
        assert tool.unassigns == []
        assert tool.items["item-98"] == "ben"
        assert ClaimFile(root).read().of("T9.98") is None

    def test_a_holder_outside_the_team_is_named_by_their_account(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        tool.items["item-98"] = "zed"
        subject = assignee(root, home, host, tool, console(["y"]))

        assert asyncio.run(subject.ensure(["T9.98"])) == []
        assert subject.others == {"T9.98": "zed"}

    def test_require_refuses_a_ticket_of_another_person_and_names_them(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        tool.items["item-98"] = "ben"
        subject = assignee(root, home, host, tool, console(["y"]))

        with pytest.raises(SETicketAssigneeHeld) as error:
            asyncio.run(subject.require("T9.98"))

        assert "ben" in error.value.cause
        assert tool.assigns == []
        assert tool.unassigns == []

    def test_require_claims_an_unassigned_ticket(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        asyncio.run(assignee(root, home, host, tool, console(["y"])).require("T9.98"))

        assert tool.assigns == [("item-98", "ana")]

    def test_a_ticket_of_someone_else_is_left_with_no_thread(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        tool.items["item-98"] = "ben"
        screen = console(["y"])
        subject = assignee(root, home, host, tool, screen)
        executor = StandInExecutor()

        async def leave_with_no_thread() -> None:
            executor.install()
            (result,) = await asyncio.gather(subject.ensure(["T9.98"]), return_exceptions=True)
            assert executor.refused == []
            assert result == []
            assert subject.others == {"T9.98": "ben"}
            assert TicketAssignee.LEAVE_QUESTION.format(ticket="T9.98", holder="ben") in printed(screen)

        asyncio.run(leave_with_no_thread())
