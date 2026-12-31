from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.board.babysit.gate.gate import TicketGates
from hscaffold.module.ticket.approval.exception import SEApprovalByAgent
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushRefused
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from tests.module.ticket.push.approval.gate.helpers import a_console, events, write_push_line
from tests.module.ticket.run.helpers import TICKET, a_task, write_approved_plan


class TestTicketGates:
    def _plan(self, root: Path, approved: bool = True) -> TicketPlanFile:
        tasks = [a_task("K01"), a_task("K02", depends_on=["K01"])]
        return write_approved_plan(root, tasks, approved=approved)

    def _gates(self, root: Path, agent: bool = False) -> TicketGates:
        return TicketGates(root, console=a_console(agent))

    def test_an_awaiting_plan_is_not_approved(self, tmp_path: Path) -> None:
        self._plan(tmp_path, approved=False)
        assert self._gates(tmp_path).plan_approved(TICKET) is False

    def test_a_plan_is_approved_once_the_person_approval_is_recorded(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path, approved=False)
        gates = self._gates(tmp_path)
        asyncio.run(gates.approve_plan(TICKET))
        assert gates.plan_approved(TICKET) is True
        assert plan.approved()
        assert plan.current()

    def test_an_agent_cannot_approve_a_plan(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path, approved=False)
        with pytest.raises(SEApprovalByAgent):
            asyncio.run(self._gates(tmp_path, agent=True).approve_plan(TICKET))
        assert not plan.approved()

    def test_awaiting_the_review_writes_the_push_line(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path)
        self._gates(tmp_path).await_review(TICKET)
        assert plan.path.read_text(encoding="utf-8").splitlines()[1] == plan.push_awaiting_line()

    def test_awaiting_the_review_a_second_time_writes_nothing(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path)
        gates = self._gates(tmp_path)
        gates.await_review(TICKET)
        first = plan.path.read_bytes()
        gates.await_review(TICKET)
        assert plan.path.read_bytes() == first
        assert plan.path.read_text(encoding="utf-8").count(plan.push_awaiting_line() + "\n") == 1
        assert len(events(tmp_path, PushApprovalGate.AWAITING_EVENT)) == 1

    def test_the_push_is_not_approved_without_a_push_line(self, tmp_path: Path) -> None:
        self._plan(tmp_path)
        assert asyncio.run(self._gates(tmp_path).push_approved(TICKET)) is False

    def test_the_push_is_not_approved_while_it_awaits_the_review(self, tmp_path: Path) -> None:
        self._plan(tmp_path)
        gates = self._gates(tmp_path)
        gates.await_review(TICKET)
        assert asyncio.run(gates.push_approved(TICKET)) is False

    def test_the_push_is_approved_once_a_person_writes_the_approval(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path)
        gates = self._gates(tmp_path)
        gates.await_review(TICKET)
        write_push_line(plan, approved=True)
        assert asyncio.run(gates.push_approved(TICKET)) is True

    def test_a_push_approval_written_by_an_agent_is_refused(self, tmp_path: Path) -> None:
        plan = self._plan(tmp_path)
        write_push_line(plan, approved=True)
        with pytest.raises(SETicketPushRefused):
            asyncio.run(self._gates(tmp_path, agent=True).push_approved(TICKET))
