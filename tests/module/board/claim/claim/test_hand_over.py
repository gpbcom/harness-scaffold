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
from hscaffold.module.board.claim.exception import SEClaimNotHolder, SEClaimPersonUnknown
from hscaffold.module.board.claim.file.file import ClaimFile
from tests.module.board.claim.claim.helpers import account_of, hold_opaque
from tests.module.board.claim.claim.network.tool import NetworkTool
from tests.module.board.claim.stand_in_tool import StandInTool


class TestHandOver:
    def test_ana_hands_over_to_ben_and_the_record_keeps_ana(
        self, project: Path, tool: StandInTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        assert asyncio.run(claim_as("ana").hand_over("T9.98", "ben")) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) == asyncio.run(tool.find_account("ben-pm"))
        claims = ClaimFile(project).read().claims
        assert [(claim.person, claim.handed_over_from) for claim in claims] == [("ben", "ana")]

    def test_a_hand_over_by_someone_who_is_not_the_holder_is_refused(
        self, project: Path, tool: StandInTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        before = asyncio.run(tool.read_item("item-98"))
        with pytest.raises(SEClaimNotHolder):
            asyncio.run(claim_as("ben").hand_over("T9.98", "lea"))
        assert asyncio.run(tool.read_item("item-98")) == before
        assert [claim.person for claim in ClaimFile(project).read().claims] == ["ana"]

    @pytest.mark.parametrize("receiver", ["old", "nobody"])
    def test_a_receiver_who_is_unknown_or_inactive_is_refused(
        self, project: Path, tool: StandInTool, claim_as: Callable[..., TicketClaim], receiver: str
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        before = asyncio.run(tool.read_item("item-98"))
        with pytest.raises(SEClaimPersonUnknown):
            asyncio.run(claim_as("ana").hand_over("T9.98", receiver))
        assert asyncio.run(tool.read_item("item-98")) == before
        assert [claim.person for claim in ClaimFile(project).read().claims] == ["ana"]

    def test_a_hand_over_to_oneself_writes_nothing(
        self, project: Path, tool: StandInTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        asyncio.run(claim_as("ana").take(["T9.98"]))
        calls = list(tool.calls)
        record = ClaimFile(project).read().of("T9.98")
        assert asyncio.run(claim_as("ana").hand_over("T9.98", "ana")) == ExitCode.SUCCESS
        assert tool.calls == calls
        assert ClaimFile(project).read().of("T9.98") == record

    def test_the_holder_read_with_an_opaque_id_hands_over_to_ben(
        self, project: Path, tool: StandInTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        hold_opaque(tool, "T9.98", "ana")
        assert asyncio.run(claim_as("ana").hand_over("T9.98", "ben")) == ExitCode.SUCCESS
        assert asyncio.run(tool.assignee("item-98")) == asyncio.run(tool.find_account("ben-pm"))
        assert [claim.person for claim in ClaimFile(project).read().claims] == ["ben"]

    def test_a_hand_over_completes_with_a_tool_whose_calls_suspend(
        self, tool: NetworkTool, claim_as: Callable[..., TicketClaim]
    ) -> None:
        hold_opaque(tool, "T9.98", "ana")

        assert asyncio.run(claim_as("ana").hand_over("T9.98", "ben")) == ExitCode.SUCCESS
        assert tool.items["item-98"].assignee == account_of("ben")
        assert set(tool.sent) == {"read_item", "assignee", "find_account", "unassign", "assign"}
