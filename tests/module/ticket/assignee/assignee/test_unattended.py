from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.assignee.exception import SETicketAssigneeDeclined, SETicketAssigneeUnattended
from tests.module.ticket.assignee.helpers import assignee, console
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool


class TestTicketAssigneeUnattended:
    @pytest.mark.parametrize("holder", [None, "ben"])
    def test_with_no_terminal_a_ticket_that_needs_an_answer_stops(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool, holder: Optional[str]
    ) -> None:
        tool.items["item-98"] = holder
        subject = assignee(root, home, host, tool, console([], interactive=False))

        with pytest.raises(SETicketAssigneeUnattended):
            asyncio.run(subject.ensure(["T9.98"]))

        assert tool.assigns == []
        assert tool.unassigns == []
        assert ClaimFile(root).read().of("T9.98") is None

    def test_with_no_terminal_a_ticket_of_the_person_starts(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        tool.items["item-98"] = "ana"

        result = asyncio.run(assignee(root, home, host, tool, console([], interactive=False)).ensure(["T9.98"]))

        assert result == ["T9.98"]

    def test_a_declined_claim_stops_and_assigns_nothing(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        subject = assignee(root, home, host, tool, console(["n"]))

        with pytest.raises(SETicketAssigneeDeclined):
            asyncio.run(subject.ensure(["T9.98"]))

        assert tool.assigns == []
        assert ClaimFile(root).read().of("T9.98") is None
