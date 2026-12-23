from __future__ import annotations

import asyncio
import logging
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.exception import SETicketPlanMissing
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting, SETicketPushRefused
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.push.approval.gate.helpers import (
    a_gate,
    a_plan,
    events,
    snapshot,
    write_push_line,
)
from tests.module.ticket.run.helpers import TICKET, git


class TestPushApprovalGateCheck:
    def test_with_no_push_line_the_check_returns_false(self, tmp_path: Path) -> None:
        a_plan(tmp_path)
        assert asyncio.run(a_gate(tmp_path).check(TICKET, True)) is False

    def test_a_missing_plan_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketPlanMissing):
            asyncio.run(a_gate(tmp_path).check(TICKET, True))

    def test_a_complete_ticket_awaiting_the_review_is_refused_and_says_how_to_approve(self, tmp_path: Path) -> None:
        plan = a_plan(tmp_path)
        write_push_line(plan, approved=False)
        with pytest.raises(SETicketPushAwaiting) as caught:
            asyncio.run(a_gate(tmp_path).check(TICKET, True))
        assert plan.push_awaiting_line() in caught.value.cause
        assert str(plan.path) in caught.value.cause
        assert plan.push_approved_line() in caught.value.action
        assert caught.value.EXIT_CODE != ExitCode.SUCCESS

    def test_a_complete_ticket_awaiting_the_review_logs_an_error(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        write_push_line(a_plan(tmp_path), approved=False)
        with caplog.at_level(logging.DEBUG, logger="hscaffold"), pytest.raises(SETicketPushAwaiting):
            asyncio.run(a_gate(tmp_path).check(TICKET, True))
        assert [record for record in caplog.records if record.levelno == logging.ERROR]

    def test_the_refusal_commits_nothing(self, tmp_path: Path) -> None:
        repository = SampleRepository().create(tmp_path)
        write_push_line(a_plan(repository), approved=False)
        head = git(repository, "rev-parse", "HEAD")
        with pytest.raises(SETicketPushAwaiting):
            asyncio.run(a_gate(repository).check(TICKET, True))
        assert git(repository, "rev-parse", "HEAD") == head

    def test_an_incomplete_ticket_awaiting_the_review_returns_false(self, tmp_path: Path) -> None:
        write_push_line(a_plan(tmp_path), approved=False)
        before = snapshot(tmp_path)
        assert asyncio.run(a_gate(tmp_path).check(TICKET, False)) is False
        assert snapshot(tmp_path) == before

    def test_an_approval_written_by_an_agent_is_refused_logged_and_recorded(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        write_push_line(a_plan(tmp_path), approved=True)
        with caplog.at_level(logging.DEBUG, logger="hscaffold"), pytest.raises(SETicketPushRefused):
            asyncio.run(a_gate(tmp_path, agent=True).check(TICKET, True))
        assert [record for record in caplog.records if record.levelno == logging.ERROR]
        assert len(events(tmp_path, PushApprovalGate.REFUSED_EVENT)) == 1

    def test_an_approval_on_an_incomplete_ticket_is_void(self, tmp_path: Path) -> None:
        plan = a_plan(tmp_path)
        write_push_line(plan, approved=True)
        assert asyncio.run(a_gate(tmp_path).check(TICKET, False)) is False
        assert plan.push() == "AWAITING CODE REVIEW"
        assert len(events(tmp_path, PushApprovalGate.EARLY_EVENT)) == 1

    def test_a_persons_approval_on_a_complete_ticket_returns_true_and_is_recorded_once(self, tmp_path: Path) -> None:
        write_push_line(a_plan(tmp_path), approved=True)
        gate = a_gate(tmp_path)
        assert asyncio.run(gate.check(TICKET, True)) is True
        assert asyncio.run(gate.check(TICKET, True)) is True
        assert len(events(tmp_path, PushApprovalGate.APPROVED_EVENT)) == 1
