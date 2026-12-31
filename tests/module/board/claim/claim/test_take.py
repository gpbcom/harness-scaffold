from __future__ import annotations

# Standard library imports
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolUnreachableError
from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.module.board.claim.claim import TicketClaim
from hscaffold.module.board.claim.exception import (
    SEClaimAccountUnverified,
    SEClaimItemMissing,
    SEClaimNoAssignee,
    SEClaimRaced,
    SEClaimTakeOverRefused,
    SEClaimTicketDone,
    SEClaimToolUnreachable,
)
from hscaffold.module.board.claim.file.file import ClaimFile
from tests.module.board.claim.claim.helpers import account_of, hold, hold_opaque
from tests.module.board.claim.claim.network.tool import NetworkTool
from tests.module.board.claim.stand_in_tool import StandInTool


class TestTake:
    def test_a_free_ticket_is_claimed_and_recorded(
        self,
        claim_as: Callable[..., TicketClaim],
        tool: StandInTool,
        project: Path,
        now: datetime,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        code = asyncio.run(claim_as("ana").take(["T9.98"]))

        assert code == ExitCode.SUCCESS
        assert tool.items["item-98"].assignee == account_of("ana")
        record = ClaimFile(project).read().of("T9.98")
        assert record is not None
        assert record.person == "ana"
        assert record.verified == ClaimVerification.STATED
        assert record.claimed_at == now
        out = capsys.readouterr().out
        assert "T9.98 claimed by ana" in out
        assert "hscaffold ticket plan T9.98" in out

    def test_a_claim_completes_with_a_tool_that_runs_its_own_event_loop(
        self, claim_as: Callable[..., TicketClaim], tool: NetworkTool
    ) -> None:
        hold_opaque(tool, "T9.98", "ana")

        code = asyncio.run(claim_as("lea").take(["T9.98"], take_over=True))

        assert code == ExitCode.SUCCESS
        assert tool.items["item-98"].assignee == account_of("lea")
        assert set(tool.sent) == {"read_item", "assignee", "find_account", "unassign", "assign"}

    def test_a_ticket_held_by_another_person_is_refused_and_left_unchanged(
        self,
        claim_as: Callable[..., TicketClaim],
        tool: StandInTool,
        project: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        hold(tool, "T9.98", "ana")

        code = asyncio.run(claim_as("ben").take(["T9.98"]))

        assert code != ExitCode.SUCCESS
        assert "ana" in capsys.readouterr().out
        assert tool.items["item-98"].assignee == account_of("ana")
        assert tool.calls == []
        assert not ClaimFile(project).path().exists()

    def test_the_holder_claiming_again_writes_nothing(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        hold(tool, "T9.98", "ana")

        code = asyncio.run(claim_as("ana").take(["T9.98"]))

        assert code == ExitCode.SUCCESS
        assert tool.calls == []
        assert not ClaimFile(project).path().exists()

    def test_a_group_claims_the_free_tickets_and_reports_the_held_ones(
        self,
        claim_as: Callable[..., TicketClaim],
        tool: StandInTool,
        project: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        hold(tool, "T9.98", "ana")

        code = asyncio.run(claim_as("ben").take(["T9.98", "T9.99"]))

        assert code == ExitCode.FAILURE
        assert tool.items["item-98"].assignee == account_of("ana")
        assert tool.items["item-99"].assignee == account_of("ben")
        register = ClaimFile(project).read()
        assert register.of("T9.98") is None
        assert register.of("T9.99") is not None
        assert "T9.99 claimed by ben" in capsys.readouterr().out

    def test_a_group_of_free_tickets_is_all_claimed(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        code = asyncio.run(claim_as("ben").take(["T9.98", "T9.99"]))

        assert code == ExitCode.SUCCESS
        assert tool.calls == ["assign item-98 acct-ben", "assign item-99 acct-ben"]
        assert {claim.ticket for claim in ClaimFile(project).read().claims} == {"T9.98", "T9.99"}

    def test_a_tool_with_no_assignee_refuses_and_writes_nothing(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        tool.no_assignee = True

        with pytest.raises(SEClaimNoAssignee):
            asyncio.run(claim_as("ana").take(["T9.98"]))

        assert not ClaimFile(project).path().exists()

    def test_nothing_stated_and_nothing_verified_is_refused_without_reading_git_config(
        self,
        claim_as: Callable[..., TicketClaim],
        tool: StandInTool,
        project: Path,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        config = tmp_path / "gitconfig"
        config.write_text("[user]\n\tname = Ben Stone\n\temail = ben@example.test\n", encoding="utf-8")
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

        with pytest.raises(SEClaimAccountUnverified):
            asyncio.run(claim_as(None).take(["T9.98"]))

        assert tool.calls == []
        assert not ClaimFile(project).path().exists()

    def test_a_person_stated_who_is_not_in_the_team_is_refused(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        with pytest.raises(SEClaimAccountUnverified):
            asyncio.run(claim_as("zed").take(["T9.98"]))

        assert tool.calls == []
        assert not ClaimFile(project).path().exists()

    def test_a_closed_item_is_refused(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        with pytest.raises(SEClaimTicketDone):
            asyncio.run(claim_as("ana").take(["T9.97"]))

        assert tool.calls == []
        assert not ClaimFile(project).path().exists()

    def test_an_unknown_ticket_is_refused(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        with pytest.raises(SEClaimItemMissing):
            asyncio.run(claim_as("ana").take(["T9.50"]))

        assert tool.calls == []
        assert not ClaimFile(project).path().exists()

    def test_a_lead_takes_a_ticket_over_and_the_record_keeps_the_previous_holder(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        hold(tool, "T9.98", "ana")

        code = asyncio.run(claim_as("lea").take(["T9.98"], take_over=True))

        assert code == ExitCode.SUCCESS
        assert tool.items["item-98"].assignee == account_of("lea")
        assert tool.calls == ["unassign item-98", "assign item-98 acct-lea"]
        record = ClaimFile(project).read().of("T9.98")
        assert record is not None
        assert record.person == "lea"
        assert record.handed_over_from == "ana"

    def test_a_person_without_the_take_over_role_is_refused(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        hold(tool, "T9.98", "ana")

        with pytest.raises(SEClaimTakeOverRefused):
            asyncio.run(claim_as("ben").take(["T9.98"], take_over=True))

        assert tool.items["item-98"].assignee == account_of("ana")
        assert tool.calls == []
        assert not ClaimFile(project).path().exists()

    def test_a_holder_idle_past_the_idle_days_is_released_then_replaced(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path, now: datetime
    ) -> None:
        hold(tool, "T9.98", "ana")
        old = now - timedelta(days=30)
        record = ClaimRecord(
            ticket="T9.98", person="ana", verified=ClaimVerification.STATED, claimed_at=old, last_activity_at=old
        )
        ClaimFile(project).write(ClaimRegister(claims=[record]))

        code = asyncio.run(claim_as("ben", idle_days=7).take(["T9.98"]))

        assert code == ExitCode.SUCCESS
        assert tool.calls == ["unassign item-98", "assign item-98 acct-ben"]
        assert tool.items["item-98"].assignee == account_of("ben")
        current = ClaimFile(project).read().of("T9.98")
        assert current is not None
        assert current.person == "ben"
        assert current.release_reason is None

    def test_a_holder_active_within_the_idle_days_keeps_the_ticket(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path, now: datetime
    ) -> None:
        hold(tool, "T9.98", "ana")
        recent = now - timedelta(days=2)
        record = ClaimRecord(
            ticket="T9.98", person="ana", verified=ClaimVerification.STATED, claimed_at=recent, last_activity_at=recent
        )
        ClaimFile(project).write(ClaimRegister(claims=[record]))

        code = asyncio.run(claim_as("ben", idle_days=7).take(["T9.98"]))

        assert code == ExitCode.FAILURE
        assert tool.calls == []

    def test_another_account_winning_the_read_back_is_a_race(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        tool.race_with(account_of("ben"))

        with pytest.raises(SEClaimRaced):
            asyncio.run(claim_as("ana").take(["T9.98"]))

        assert not ClaimFile(project).path().exists()

    def test_a_tool_that_cannot_be_reached_is_reported(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        tool.fail_with(SEProjectToolUnreachableError(tool.ID, "read_item", "No network.", "Try again."))

        with pytest.raises(SEClaimToolUnreachable):
            asyncio.run(claim_as("ana").take(["T9.98"]))

        assert not ClaimFile(project).path().exists()

    def test_the_holder_read_with_an_opaque_id_claiming_again_writes_nothing(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, project: Path
    ) -> None:
        hold_opaque(tool, "T9.98", "ana")

        code = asyncio.run(claim_as("ana").take(["T9.98"]))

        assert code == ExitCode.SUCCESS
        assert tool.calls == []
        assert not ClaimFile(project).path().exists()

    def test_a_second_claim_names_the_holder_read_with_an_opaque_id(
        self, claim_as: Callable[..., TicketClaim], tool: StandInTool, capsys: pytest.CaptureFixture[str]
    ) -> None:
        hold_opaque(tool, "T9.98", "ana")

        code = asyncio.run(claim_as("ben").take(["T9.98"]))

        out = capsys.readouterr().out
        assert code == ExitCode.FAILURE
        assert "ana" in out
        assert "no person" not in out
        assert tool.calls == []
