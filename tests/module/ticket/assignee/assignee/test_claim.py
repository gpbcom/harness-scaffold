from __future__ import annotations

import asyncio
import logging
from pathlib import Path

import pytest

from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.ticket.assignee.assignee import TicketAssignee
from tests.core.runnable.executor.stand_in_executor import StandInExecutor
from tests.module.ticket.assignee.helpers import (
    NOW,
    assignee,
    console,
    printed,
    write_harness,
    write_settings,
)
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.lookup.stand_in_lookup import StandInLookup
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool


class TestTicketAssigneeClaim:
    def _claim_of(self, root: Path, ticket: str, person: str) -> None:
        record = ClaimRecord(
            ticket=ticket,
            person=person,
            verified=ClaimVerification.HOST_CREDENTIAL,
            claimed_at=NOW,
            last_activity_at=NOW,
        )
        ClaimFile(root).write(ClaimRegister(claims=[record]))

    def test_the_question_names_the_ticket_and_the_verified_account(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        screen = console(["y"])

        asyncio.run(assignee(root, home, host, tool, screen).ensure(["T9.98"]))

        assert TicketAssignee.CONFIRM_QUESTION.format(tickets="T9.98", login="ana") in printed(screen)

    def test_a_confirmed_claim_assigns_the_item_to_the_account_of_the_person(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        subject = assignee(root, home, host, tool, console(["y"]))

        result = asyncio.run(subject.ensure(["T9.98"]))

        assert result == ["T9.98"]
        assert tool.assigns == [("item-98", "ana")]
        assert subject.assigned == ["T9.98"]
        assert subject.kept == []

    def test_a_confirmed_claim_writes_the_record_of_the_person(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        asyncio.run(assignee(root, home, host, tool, console(["y"])).ensure(["T9.98"]))

        record = ClaimFile(root).read().of("T9.98")

        assert record is not None
        assert record.person == "ana"
        assert record.verified == ClaimVerification.HOST_CREDENTIAL
        assert record.claimed_at == NOW
        assert record.last_activity_at == NOW
        assert record.handed_over_from is None

    def test_a_person_stated_on_plain_git_claims_as_stated(self, root: Path, home: Path, tool: StandInTool) -> None:
        write_settings(home, "ana")

        asyncio.run(assignee(root, home, StandInHost("ana", accounts=False), tool, console(["y"])).ensure(["T9.98"]))

        record = ClaimFile(root).read().of("T9.98")
        assert record is not None
        assert record.verified == ClaimVerification.STATED

    def test_a_confirmed_claim_says_the_ticket_is_assigned_to_the_person(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        screen = console(["y"])

        asyncio.run(assignee(root, home, host, tool, screen).ensure(["T9.98"]))

        assert TicketAssignee.ASSIGNED_LINE.format(ticket="T9.98", login="ana") in printed(screen)

    @pytest.mark.parametrize("handle", ["ana", "ANA"])
    def test_a_ticket_of_the_person_is_kept_with_no_question(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool, handle: str
    ) -> None:
        tool.items["item-98"] = handle
        screen = console([])
        subject = assignee(root, home, host, tool, screen)

        result = asyncio.run(subject.ensure(["T9.98"]))

        assert result == ["T9.98"]
        assert subject.kept == ["T9.98"]
        assert subject.assigned == []
        assert tool.assigns == []
        assert "Confirm?" not in printed(screen)

    def test_a_second_ensure_asks_nothing_again(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        screen = console(["y"])
        subject = assignee(root, home, host, tool, screen)
        asyncio.run(subject.ensure(["T9.98"]))

        result = asyncio.run(subject.ensure(["T9.98"]))

        assert result == ["T9.98"]
        assert printed(screen).count("Confirm?") == 1
        assert len(tool.assigns) == 1

    def test_a_one_person_team_with_a_claim_is_asked_nothing(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        write_harness(root, ["ana"])
        self._claim_of(root, "T9.97", "ana")
        screen = console([])

        result = asyncio.run(assignee(root, home, host, tool, screen).ensure(["T9.98"]))

        assert result == ["T9.98"]
        assert tool.assigns == [("item-98", "ana")]
        assert "Confirm?" not in printed(screen)

    def test_a_one_person_team_with_no_claim_yet_is_asked(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        write_harness(root, ["ana"])
        screen = console(["y"])

        asyncio.run(assignee(root, home, host, tool, screen).ensure(["T9.98"]))

        assert printed(screen).count("Confirm?") == 1

    def test_a_project_with_no_team_lets_every_ticket_through_and_touches_no_adapter(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        write_harness(root)
        screen = console([])
        subject = assignee(root, home, host, tool, screen)

        result = asyncio.run(subject.ensure(["T9.98", "T9.99"]))

        assert subject.active() is False
        assert result == ["T9.98", "T9.99"]
        assert printed(screen) == ""
        assert isinstance(subject.lookup, StandInLookup)
        assert subject.lookup.asked == []
        assert tool.assigns == []

    def test_a_project_with_a_team_is_active(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        assert assignee(root, home, host, tool, console([])).active() is True

    def test_no_email_token_or_typed_answer_is_logged(
        self,
        root: Path,
        home: Path,
        host: StandInHost,
        tool: StandInTool,
        caplog: pytest.LogCaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setenv("GH_TOKEN", "ghp-secret-token-value")
        caplog.set_level(logging.DEBUG)

        asyncio.run(assignee(root, home, host, tool, console(["YeS"])).ensure(["T9.98"]))

        assert tool.assigns == [("item-98", "ana")]
        assert "@example.com" not in caplog.text
        assert "ghp-secret-token-value" not in caplog.text
        assert "YeS" not in caplog.text

    def test_the_claim_is_confirmed_with_no_thread(
        self, root: Path, home: Path, host: StandInHost, tool: StandInTool
    ) -> None:
        subject = assignee(root, home, host, tool, console(["y"]))
        executor = StandInExecutor()

        async def confirm_with_no_thread() -> None:
            executor.install()
            (result,) = await asyncio.gather(subject.ensure(["T9.98"]), return_exceptions=True)
            assert executor.refused == []
            assert result == ["T9.98"]
            assert tool.assigns == [("item-98", "ana")]

        asyncio.run(confirm_with_no_thread())
