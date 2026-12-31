from __future__ import annotations

import inspect
from asyncio import run
from pathlib import Path
from typing import List, Sequence

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.assignee.exception import SETicketAssigneeHeld, SETicketAssigneeUnattended
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.planning import TicketPlanning
from tests.module.ticket.assignee.flow.stand_in_assignee import StandInAssignee
from tests.module.ticket.assignee.helpers import assignee as a_claim
from tests.module.ticket.assignee.helpers import console, write_board, write_harness, write_settings
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool
from tests.module.ticket.plan.planning.helpers import (
    TICKET,
    adapter,
    an_answer,
    planning,
    project,
    prompts,
    valid_tasks,
)


class TestTicketPlanningAssignee:
    def test_the_ticket_is_claimed_before_the_planner_is_asked_and_the_plan_is_written(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        folder = project(tmp_path)
        assignee = StandInAssignee(tmp_path)
        prompts_at_claim: List[List[str]] = []
        claim = assignee.ensure

        async def ensure(ticket_ids: Sequence[str]) -> List[str]:
            prompts_at_claim.append(prompts(tmp_path, "log", "planner"))
            return await claim(ticket_ids)

        monkeypatch.setattr(assignee, "ensure", ensure)
        tool = adapter(tmp_path, "log", [an_answer(valid_tasks())])
        flow = TicketPlanning(tmp_path, adapter=tool, assignee=assignee)

        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS

        assert assignee.calls == [[TICKET]]
        assert prompts_at_claim == [[]]
        assert len(prompts(tmp_path, "log", "planner")) == 1
        assert [task.id for task in TicketPlanFile(folder).tasks()] == ["K01", "K02", "K03"]

    def test_a_ticket_held_by_another_person_is_not_planned(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        assignee = StandInAssignee(tmp_path, own=[])
        tool = adapter(tmp_path, "log", [an_answer(valid_tasks())])
        flow = TicketPlanning(tmp_path, adapter=tool, assignee=assignee)

        with pytest.raises(SETicketAssigneeHeld):
            run(flow.plan(TICKET))

        assert assignee.calls == [[TICKET]]
        assert not (folder / "PLAN.md").exists()
        assert prompts(tmp_path, "log", "planner") == []

    def test_a_claim_that_fails_stops_the_plan_with_its_own_error(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        error = SETicketAssigneeUnattended("Nobody can confirm the account.", "Run the command in a terminal.")
        assignee = StandInAssignee(tmp_path, error=error)
        tool = adapter(tmp_path, "log", [an_answer(valid_tasks())])
        flow = TicketPlanning(tmp_path, adapter=tool, assignee=assignee)

        with pytest.raises(SETicketAssigneeUnattended) as raised:
            run(flow.plan(TICKET))

        assert raised.value is error
        assert not (folder / "PLAN.md").exists()
        assert prompts(tmp_path, "log", "planner") == []

    def test_a_project_with_no_team_section_is_planned_as_before(self, tmp_path: Path) -> None:
        folder = project(tmp_path)
        flow, _ = planning(tmp_path, adapter(tmp_path, "log", [an_answer(valid_tasks())]))

        assert not flow.assignee.active()
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        assert (folder / "PLAN.md").is_file()

    def test_a_ticket_with_no_page_held_by_another_person_on_the_board_calls_no_agent(self, tmp_path: Path) -> None:
        folder = project(tmp_path, ticket=None)
        write_harness(tmp_path, ["ana", "ben"])
        write_board(tmp_path, {TICKET: "item-1"})
        write_settings(tmp_path / "home")
        board = StandInTool({"item-1": "ben"}, accounts=["ana", "ben"])
        claim = a_claim(tmp_path, tmp_path / "home", StandInHost("ana"), board, console(["y"]))
        tool = adapter(tmp_path, "log", [an_answer(valid_tasks())])

        with pytest.raises(SETicketAssigneeHeld):
            run(TicketPlanning(tmp_path, adapter=tool, assignee=claim).plan(TICKET))

        assert prompts(tmp_path, "log", "ticket-writer") == []
        assert prompts(tmp_path, "log", "planner") == []
        assert not (folder / "TICKET.md").exists()

    def test_no_assignee_call_is_sent_to_a_thread(self) -> None:
        module = inspect.getmodule(TicketPlanning)

        assert module is not None
        assert "to_thread" not in inspect.getsource(module)
