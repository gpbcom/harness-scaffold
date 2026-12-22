from __future__ import annotations

import io
import logging
from pathlib import Path

import pytest

from hscaffold.module.ticket.exception import SETicketIdInvalid, SETicketPlanMissing
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.push.approval.gate.helpers import a_console, a_gate, a_plan, events, write_push_line
from tests.module.ticket.run.helpers import TICKET, git


class TestPushApprovalGateAwait:
    def test_the_awaiting_line_is_written_right_after_the_plan_line(self, tmp_path: Path) -> None:
        plan = a_plan(tmp_path)
        a_gate(tmp_path).await_review(TICKET)
        lines = plan.path.read_text(encoding="utf-8").splitlines()
        assert lines[0] == plan.approved_line()
        assert lines[1] == plan.push_awaiting_line()

    def test_the_review_is_recorded(self, tmp_path: Path) -> None:
        a_plan(tmp_path)
        a_gate(tmp_path).await_review(TICKET)
        assert len(events(tmp_path, PushApprovalGate.AWAITING_EVENT)) == 1

    def test_the_next_step_is_printed(self, tmp_path: Path) -> None:
        plan = a_plan(tmp_path)
        stdout = io.StringIO()
        console = a_console(stdout=stdout)
        PushApprovalGate(tmp_path, console=console).await_review(TICKET)
        printed = stdout.getvalue()
        assert TICKET in printed
        assert plan.push_approved_line() in printed
        assert "hscaffold ticket run" in printed

    def test_the_plan_stays_approved_and_current(self, tmp_path: Path) -> None:
        plan = a_plan(tmp_path)
        a_gate(tmp_path).await_review(TICKET)
        assert plan.approved()
        assert plan.current()

    def test_nothing_is_committed(self, tmp_path: Path) -> None:
        repository = SampleRepository().create(tmp_path)
        a_plan(repository)
        head = git(repository, "rev-parse", "HEAD")
        a_gate(repository).await_review(TICKET)
        assert git(repository, "rev-parse", "HEAD") == head

    def test_an_approval_written_during_the_run_is_refused_and_set_back(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        plan = a_plan(tmp_path)
        write_push_line(plan, approved=True)
        with caplog.at_level(logging.DEBUG, logger="hscaffold"):
            a_gate(tmp_path).await_review(TICKET)
        assert [record for record in caplog.records if record.levelno == logging.ERROR]
        assert len(events(tmp_path, PushApprovalGate.REFUSED_EVENT)) == 1
        assert plan.push() == "AWAITING CODE REVIEW"

    def test_a_missing_plan_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketPlanMissing):
            a_gate(tmp_path).await_review(TICKET)

    def test_an_invalid_ticket_id_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketIdInvalid):
            a_gate(tmp_path).await_review("ticket")
