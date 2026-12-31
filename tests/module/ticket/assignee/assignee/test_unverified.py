from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.model.extension.adapter.git.enums import GitAccountKind
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.assignee.exception import SETicketAssigneeUnverified
from tests.module.ticket.assignee.helpers import assignee, console
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool


class TestTicketAssigneeUnverified:
    @pytest.mark.parametrize(
        "host",
        [
            StandInHost("ana", accounts=False),
            StandInHost("zed"),
            StandInHost("ana", kind=GitAccountKind.AUTOMATION),
            StandInHost("ci-bot", kind=GitAccountKind.AUTOMATION),
        ],
        ids=["plain-git-nobody-stated", "account-of-nobody", "automation-of-a-login", "automation"],
    )
    def test_an_account_that_cannot_be_verified_never_becomes_the_assignee(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        subject = assignee(root, home, host, tool, console(["y"]))

        with pytest.raises(SETicketAssigneeUnverified) as error:
            asyncio.run(subject.ensure(["T9.98"]))

        assert "hscaffold whoami --set" in error.value.action
        assert tool.assigns == []
        assert tool.items["item-98"] is None
        assert ClaimFile(root).read().of("T9.98") is None
