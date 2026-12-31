from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.exception import SETicketPlanNotApproved
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting
from hscaffold.module.ticket.review.exception import SETicketReviewBlocked
from tests.module.ticket.notify.stand_in_program import StandInProgram
from tests.module.ticket.run.helpers import (
    TICKET,
    a_blocking_answer,
    a_ready_repository,
    a_task,
    a_ticket_run,
    write_approved_plan,
)


class TestTicketRunNotify:
    def _ready(self, tmp_path: Path) -> Tuple[Path, List[PlanTask], StandInProgram]:
        tasks = [
            a_task("K01", agent="test-writer", files=["tests/test_new.py"]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/new.py"]),
        ]
        return a_ready_repository(tmp_path, tasks), tasks, StandInProgram(tmp_path / "program")

    def test_a_run_reaching_the_push_gate_sends_the_code_to_review(self, tmp_path: Path) -> None:
        root, tasks, program = self._ready(tmp_path)
        program.configure(root)
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        asyncio.run(run.execute())

        assert run.exit_code == ExitCode.SUCCESS
        (notification,) = program.notifications()
        assert notification["event"] == "code-to-review"
        assert notification["ticket"] == TICKET
        assert notification["skill"] == "tickets-approve"

    def test_a_run_that_raises_sends_the_failure_and_raises_the_same_error(self, tmp_path: Path) -> None:
        root, tasks, program = self._ready(tmp_path)
        program.configure(root)
        steps = {"review": [a_blocking_answer("src/new.py") for _ in range(8)]}
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks, steps)

        with pytest.raises(SETicketReviewBlocked):
            asyncio.run(run.execute())

        assert program.events() == ["run-failed"]

    def test_a_run_closed_before_it_succeeded_sends_that_it_stopped(self, tmp_path: Path) -> None:
        root, tasks, program = self._ready(tmp_path)
        program.configure(root)
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        async def stop() -> None:
            await run.initialize()
            await run.close()

        asyncio.run(stop())

        assert program.events() == ["run-stopped"]

    def test_two_failing_runs_of_one_ticket_each_send_the_failure(self, tmp_path: Path) -> None:
        root, tasks, program = self._ready(tmp_path)
        program.configure(root)
        steps = {"review": [a_blocking_answer("src/new.py") for _ in range(8)]}

        for name in ("first", "second"):
            _, run = a_ticket_run(root, tmp_path / name, tasks, steps)
            with pytest.raises(SETicketReviewBlocked):
                asyncio.run(run.execute())

        assert program.events() == ["run-failed", "run-failed"]

    def test_two_runs_reaching_the_push_gate_each_send_the_code_to_review(self, tmp_path: Path) -> None:
        root, tasks, program = self._ready(tmp_path)
        program.configure(root)
        _, first = a_ticket_run(root, tmp_path / "first", tasks)
        asyncio.run(first.execute())
        plan = TicketPlanFile(root / "docs" / "tickets" / TICKET)
        text = plan.path.read_text(encoding="utf-8")
        plan.path.write_text(text.replace(plan.push_awaiting_line() + "\n", "", 1), encoding="utf-8")

        _, second = a_ticket_run(root, tmp_path / "second", tasks)
        asyncio.run(second.execute())

        assert program.events() == ["code-to-review", "code-to-review"]

    def test_a_run_refused_by_the_plan_gate_sends_nothing(self, tmp_path: Path) -> None:
        root, tasks, program = self._ready(tmp_path)
        write_approved_plan(root, tasks, approved=False)
        program.configure(root)
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        with pytest.raises(SETicketPlanNotApproved):
            asyncio.run(run.execute())

        assert program.events() == []

    def test_a_run_refused_because_the_push_awaits_its_review_sends_nothing_more(self, tmp_path: Path) -> None:
        root, tasks, program = self._ready(tmp_path)
        program.configure(root)
        _, first = a_ticket_run(root, tmp_path / "first", tasks)
        asyncio.run(first.execute())
        _, second = a_ticket_run(root, tmp_path / "second", tasks)

        with pytest.raises(SETicketPushAwaiting):
            asyncio.run(second.execute())

        assert program.events() == ["code-to-review"]

    def test_without_a_notify_section_the_run_ends_as_before_and_no_program_runs(self, tmp_path: Path) -> None:
        root, tasks, program = self._ready(tmp_path)
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        asyncio.run(run.execute())

        assert run.exit_code == ExitCode.SUCCESS
        assert program.notifications() == []
        assert not (root / ".git" / "hscaffold" / "notify").exists()

    def test_a_failing_sink_does_not_fail_the_run(self, tmp_path: Path) -> None:
        root, tasks, program = self._ready(tmp_path)
        program.configure(root, [sys.executable, "-c", "raise SystemExit(1)"])
        _, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        asyncio.run(run.execute())

        assert run.exit_code == ExitCode.SUCCESS
