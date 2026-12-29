from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.exception import SETicketPlanStale
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting, SETicketPushRefused
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from hscaffold.module.ticket.review.exception import SETicketReviewBlocked
from tests.module.ticket.run.helpers import (
    TICKET,
    a_blocking_answer,
    a_ready_repository,
    a_task,
    a_ticket_run,
    git,
    write_approved_plan,
)


class TestTicketRunPush:
    def _plan(self) -> List[PlanTask]:
        return [
            a_task("K01", agent="test-writer", files=["tests/test_new.py"]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/new.py"]),
        ]

    def _plan_file(self, root: Path) -> TicketPlanFile:
        return TicketPlanFile(root / "docs" / "tickets" / TICKET)

    def _events(self, root: Path) -> List[str]:
        return TicketProgressFile(root / "docs" / "tickets" / TICKET).events()

    def _approve_again(self, root: Path, tasks: List[PlanTask]) -> None:
        """Approve a changed plan in place, so that the push line the person wrote stays in the file."""
        plan = self._plan_file(root)
        write_approved_plan(root, tasks)
        plan.write_push(plan.push_approved_line())
        with pytest.raises(SETicketPlanStale):
            asyncio.run(PlanApprovalGate(root).check(TICKET))
        plan.approve()

    def test_a_complete_run_ends_awaiting_the_code_review_and_commits_nothing(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        head = git(root, "rev-parse", "HEAD")
        _, run = a_ticket_run(root, tmp_path / "first", tasks)
        asyncio.run(run.execute())
        plan = self._plan_file(root)
        lines = plan.path.read_text(encoding="utf-8").splitlines()
        index = next(number for number, line in enumerate(lines) if line.startswith("**Plan:**"))
        assert run.exit_code == ExitCode.SUCCESS
        assert lines[index + 1] == plan.push_awaiting_line()
        assert plan.push() == "AWAITING CODE REVIEW"
        assert git(root, "rev-parse", "HEAD") == head
        assert git(root, "diff", "--cached", "--name-only") == ""
        assert (plan.path.parent / "REVIEW.md").is_file()
        assert (plan.path.parent / "tests-evidences" / "review-findings.json").is_file()
        assert PushApprovalGate.AWAITING_EVENT in self._events(root)

    def test_a_second_run_while_the_line_awaits_is_refused_and_runs_no_agent(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        _, first = a_ticket_run(root, tmp_path / "first", tasks)
        asyncio.run(first.execute())
        head = git(root, "rev-parse", "HEAD")
        adapter, second = a_ticket_run(root, tmp_path / "second", tasks)
        with pytest.raises(SETicketPushAwaiting) as raised:
            asyncio.run(second.execute())
        assert self._plan_file(root).push_awaiting_line() in raised.value.cause
        assert second.exit_code != ExitCode.SUCCESS
        assert raised.value.exit_code != ExitCode.SUCCESS
        assert git(root, "rev-parse", "HEAD") == head
        assert adapter.runs() == []

    def test_an_approval_written_before_every_task_is_integrated_does_not_count(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        plan = self._plan_file(root)
        plan.write_push(plan.push_approved_line())
        adapter, run = a_ticket_run(root, tmp_path / "stand-in", tasks)
        asyncio.run(run.execute())
        started = [item["task"] for item in adapter.runs() if item["event"] == "start"]
        assert run.push_approved is False
        assert "K01" in started
        assert "K02" in started
        assert plan.push() == "AWAITING CODE REVIEW"

    def test_an_approval_read_in_an_agents_process_is_refused_and_recorded(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        _, first = a_ticket_run(root, tmp_path / "first", tasks)
        asyncio.run(first.execute())
        plan = self._plan_file(root)
        plan.write_push(plan.push_approved_line())
        adapter, second = a_ticket_run(
            root, tmp_path / "second", tasks, environment={PushApprovalGate.AGENT_VARIABLE: "1"}
        )
        with pytest.raises(SETicketPushRefused):
            asyncio.run(second.execute())
        assert PushApprovalGate.REFUSED_EVENT in self._events(root)
        assert adapter.runs() == []

    def test_a_persons_approval_on_a_complete_ticket_is_kept_and_runs_no_agent(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        _, first = a_ticket_run(root, tmp_path / "first", tasks)
        asyncio.run(first.execute())
        plan = self._plan_file(root)
        plan.write_push(plan.push_approved_line())
        head = git(root, "rev-parse", "HEAD")
        adapter, second = a_ticket_run(root, tmp_path / "second", tasks)
        asyncio.run(second.execute())
        assert second.push_approved is True
        assert second.exit_code == ExitCode.SUCCESS
        assert adapter.runs() == []
        assert plan.push() == "APPROVED"
        assert git(root, "rev-parse", "HEAD") == head
        assert git(root, "diff", "--cached", "--name-only") == ""

    def test_a_blocking_finding_kept_past_the_fix_rounds_stops_the_run_with_no_push_line(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        steps = {"review": [a_blocking_answer("src/new.py") for _ in range(8)]}
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks, steps)
        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(run.execute())
        assert self._plan_file(root).push() == "-"
        assert run.exit_code != ExitCode.SUCCESS

    def test_a_reworded_title_approved_again_keeps_the_push_approval_and_runs_no_agent(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = a_ready_repository(tmp_path, tasks)
        _, first = a_ticket_run(root, tmp_path / "first", tasks)
        asyncio.run(first.execute())
        plan = self._plan_file(root)
        plan.write_push(plan.push_approved_line())
        _, second = a_ticket_run(root, tmp_path / "second", tasks)
        asyncio.run(second.execute())
        reworded = [tasks[0].model_copy(update={"title": "Another title"}), tasks[1]]
        self._approve_again(root, reworded)
        adapter, third = a_ticket_run(root, tmp_path / "third", reworded)
        asyncio.run(third.execute())
        assert adapter.runs() == []
        assert third.push_approved is True
        assert third.exit_code == ExitCode.SUCCESS
        assert plan.push() == "APPROVED"
