from __future__ import annotations

from asyncio import run
from pathlib import Path

import pytest

from hscaffold.engine.orchestrator.run.agent.exception import SEAgentUnavailable
from hscaffold.module.ticket.exception import SETicketCheckFailed, SETicketPlanApproved, SETicketPlanInvalid
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.plan.planning.helpers import (
    BROKEN_TICKET,
    TICKET,
    a_task,
    adapter,
    an_answer,
    cyclic_tasks,
    plan,
    planning,
    project,
    prompts,
    valid_tasks,
)


class TestTicketPlanningRefusal:
    def test_a_graph_with_a_cycle_returned_twice_is_refused_and_writes_no_plan(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        flow, _ = planning(tmp_path, adapter(tmp_path, "log", [an_answer(cyclic_tasks())]))
        with pytest.raises(SETicketPlanInvalid) as refused:
            run(flow.plan(TICKET))
        assert refused.value.__cause__ is not None
        assert len(prompts(tmp_path, "log", "planner")) == 2
        assert not (folder / "PLAN.md").exists()

    def test_a_cycle_then_a_valid_graph_is_accepted_and_the_second_prompt_held_the_first_error(
        self, tmp_path: Path
    ) -> None:
        folder = project(tmp_path)
        answers = [an_answer(cyclic_tasks()), an_answer(valid_tasks())]
        plan(tmp_path, adapter(tmp_path, "log", answers))
        first, second = prompts(tmp_path, "log", "planner")
        assert "cycle" not in first
        assert "cycle" in second
        assert [task.id for task in TicketPlanFile(folder).tasks()] == ["K01", "K02", "K03"]

    def test_an_empty_brief_refused_twice_is_sent_back_once(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        bad = valid_tasks()
        bad[1] = a_task("K02", "implementer", ["K01"], ["src/sample.py"], brief="")
        answers = [an_answer(bad), an_answer(bad), an_answer(valid_tasks())]
        plan(tmp_path, adapter(tmp_path, "log", answers))
        first, retried, sent_back = prompts(tmp_path, "log", "planner")
        assert retried == first
        assert "K02" in sent_back
        assert "brief" in sent_back
        assert TicketPlanFile(folder).exists()

    def test_an_approved_plan_is_never_replaced(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        plan(tmp_path, adapter(tmp_path, "first", [an_answer(valid_tasks())]))
        path = folder / "PLAN.md"
        text = path.read_text(encoding="utf-8").replace("🟡 Awaiting approval", "🟢 Approved", 1)
        path.write_text(text, encoding="utf-8")
        before = path.read_bytes()
        flow, _ = planning(tmp_path, adapter(tmp_path, "second", [an_answer(valid_tasks())]))
        with pytest.raises(SETicketPlanApproved):
            run(flow.plan(TICKET))
        assert path.read_bytes() == before
        assert prompts(tmp_path, "second", "planner") == []

    def test_a_ticket_with_a_broken_link_is_refused_and_starts_no_agent(self, tmp_path: Path) -> None:
        folder = project(tmp_path, ticket=BROKEN_TICKET)
        flow, _ = planning(tmp_path, adapter(tmp_path, "log", [an_answer(valid_tasks())]))
        with pytest.raises(SETicketCheckFailed):
            run(flow.plan(TICKET))
        assert prompts(tmp_path, "log", "planner") == []
        assert prompts(tmp_path, "log", "ticket-writer") == []
        assert not (folder / "PLAN.md").exists()

    def test_a_planner_that_fails_writes_no_plan(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        tool = StandInAiToolAdapter(script="print('{}')", with_headless=False)
        flow, _ = planning(tmp_path, tool)
        with pytest.raises(SEAgentUnavailable):
            run(flow.plan(TICKET))
        assert not (folder / "PLAN.md").exists()
