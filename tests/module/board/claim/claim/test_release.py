from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.claim.claim import TicketClaim
from hscaffold.module.board.claim.exception import SEClaimNotHolder
from hscaffold.module.board.claim.file.file import ClaimFile
from tests.module.board.claim.claim.helpers import hold_opaque
from tests.module.board.claim.claim.network.tool import NetworkTool
from tests.module.board.claim.stand_in_tool import StandInTool


class TestRelease:
    def test_the_holder_releases_and_the_record_is_dropped(
        self, project: Path, tool: StandInTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        assert asyncio.run(claim_as("ana").release("T9.98")) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) is None
        assert ClaimFile(project).read().of("T9.98") is None

    def test_a_non_holder_without_take_over_is_refused(
        self, project: Path, tool: StandInTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        with pytest.raises(SEClaimNotHolder):
            asyncio.run(claim_as("ben").release("T9.98"))
        assert asyncio.run(tool.assignee("item-98")) == asyncio.run(tool.find_account("ana-pm"))
        assert [claim.person for claim in ClaimFile(project).read().claims] == ["ana"]

    def test_a_lead_with_take_over_releases(
        self, project: Path, tool: StandInTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        assert asyncio.run(claim_as("lea").release("T9.98")) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) is None
        assert ClaimFile(project).read().of("T9.98") is None

    def test_an_item_with_no_assignee_exits_zero(self, tool: StandInTool, claim_as: Callable[..., TicketClaim]) -> None:
        assert asyncio.run(claim_as("ana").release("T9.98")) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) is None

    def test_the_holder_read_with_an_opaque_id_releases(
        self, tool: StandInTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        hold_opaque(tool, "T9.98", "ana")
        assert asyncio.run(claim_as("ana").release("T9.98")) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) is None

    def test_a_release_completes_with_a_tool_whose_calls_suspend(
        self, tool: NetworkTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        hold_opaque(tool, "T9.98", "ana")

        assert asyncio.run(claim_as("ana").release("T9.98")) == ExitCode.SUCCESS
        assert tool.items["item-98"].assignee is None
        assert set(tool.sent) == {"read_item", "assignee", "find_account", "unassign"}
