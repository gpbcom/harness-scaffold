from __future__ import annotations

import inspect
from asyncio import run
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.assignee.exception import SETicketAssigneeHeld
from hscaffold.module.ticket.group.planning.planning import TicketGroupPlanning
from tests.module.ticket.assignee.flow.stand_in_assignee import StandInAssignee
from tests.module.ticket.assignee.helpers import assignee as a_claim
from tests.module.ticket.assignee.helpers import console, printed, write_harness, write_settings
from tests.module.ticket.assignee.host.stand_in_host import StandInHost
from tests.module.ticket.assignee.tool.stand_in_tool import StandInTool
from tests.module.ticket.group.planning.helpers import a_console, init_repository, write_plan
from tests.module.ticket.plan.planning.helpers import adapter, an_answer, prompts, valid_tasks

TICKETS: Dict[str, List[str]] = {"T1.01": [], "T1.02": [], "T1.03": []}
ALL = ["T1.01", "T1.02", "T1.03"]


class TestTicketGroupPlanningAssignee:
    def _flow(self, root: Path, assignee: StandInAssignee) -> TicketGroupPlanning:
        console, _ = a_console()
        tool = adapter(root, "log", [an_answer(valid_tasks())])
        return TicketGroupPlanning(root, console=console, adapter=tool, assignee=assignee)

    def _plan(self, root: Path, assignee: StandInAssignee, refs: List[str]) -> Tuple[TicketGroupPlanning, ExitCode]:
        flow = self._flow(root, assignee)
        return flow, run(flow.plan(refs))

    def _plan_file(self, root: Path, ticket_id: str) -> Path:
        return root / "docs" / "tickets" / ticket_id / "PLAN.md"

    def test_the_group_is_claimed_once_before_the_planner_and_the_held_ticket_is_left_out(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        assignee = StandInAssignee(tmp_path, own=["T1.01", "T1.02"])
        flow, code = self._plan(tmp_path, assignee, ["P1"])
        assert code == ExitCode.SUCCESS
        assert assignee.calls[0] == ALL
        assert sorted(assignee.calls[1:]) == [["T1.01"], ["T1.02"]]
        assert sorted(flow.planned) == ["T1.01", "T1.02"]
        assert flow.held == ["T1.03"]
        assert flow.failed == []
        assert not self._plan_file(tmp_path, "T1.03").exists()
        asked = prompts(tmp_path, "log", "planner")
        assert asked
        assert all("docs/tickets/T1.03/" not in prompt for prompt in asked)

    def test_a_ticket_with_a_plan_is_kept_and_not_claimed_with_the_group(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        write_plan(tmp_path, "T1.02")
        before = self._plan_file(tmp_path, "T1.02").read_bytes()
        assignee = StandInAssignee(tmp_path)
        flow, code = self._plan(tmp_path, assignee, ["P1"])
        assert code == ExitCode.SUCCESS
        assert assignee.calls[0] == ["T1.01", "T1.03"]
        assert flow.kept == ["T1.02"]
        assert sorted(flow.planned) == ["T1.01", "T1.03"]
        assert flow.held == []
        assert self._plan_file(tmp_path, "T1.02").read_bytes() == before

    def test_a_group_whose_tickets_all_have_a_plan_claims_nothing(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        for ticket_id in ALL:
            write_plan(tmp_path, ticket_id)
        assignee = StandInAssignee(tmp_path)
        flow, code = self._plan(tmp_path, assignee, ["P1"])
        assert code == ExitCode.SUCCESS
        assert assignee.calls == []
        assert flow.kept == ALL

    def test_an_error_of_the_claim_comes_out_and_no_ticket_is_planned(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        error = SETicketAssigneeHeld("The claim failed.", "Run the command again.")
        assignee = StandInAssignee(tmp_path, error=error)
        flow = self._flow(tmp_path, assignee)
        with pytest.raises(SETicketAssigneeHeld):
            run(flow.plan(["P1"]))
        assert assignee.calls == [ALL]
        assert flow.planned == []
        assert prompts(tmp_path, "log", "planner") == []
        assert not any(self._plan_file(tmp_path, ticket_id).exists() for ticket_id in ALL)

    def test_one_ticket_is_claimed_by_its_planning_with_the_same_assignee(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        assignee = StandInAssignee(tmp_path)
        flow, code = self._plan(tmp_path, assignee, ["T1.01"])
        assert code == ExitCode.SUCCESS
        assert assignee.calls == [["T1.01"]]
        assert flow.assignee is assignee
        assert self._plan_file(tmp_path, "T1.01").is_file()

    def test_on_plain_git_unopened_tickets_are_claimed_once_and_each_page_holds_the_line(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        init_repository(root, TICKETS)
        write_harness(root, ["ana", "ben"])
        write_settings(tmp_path / "home")
        screen = console(["y"])
        board = StandInTool({}, accounts=["ana", "ben"], assignable=False)
        claim = a_claim(root, tmp_path / "home", StandInHost("ana"), board, screen)
        tool = adapter(root, "log", [an_answer(valid_tasks())])
        flow = TicketGroupPlanning(root, console=screen, adapter=tool, assignee=claim)

        assert run(flow.plan(["P1"])) == ExitCode.SUCCESS

        assert printed(screen).count("Confirm?") == 1
        assert sorted(flow.planned) == ALL
        for ticket_id in ALL:
            page = self._plan_file(root, ticket_id).with_name("TICKET.md")
            assert "**Assignee:** @ana" in page.read_text(encoding="utf-8")

    def test_no_assignee_call_is_sent_to_a_thread(self) -> None:
        module = inspect.getmodule(TicketGroupPlanning)

        assert module is not None
        assert "to_thread" not in inspect.getsource(module)
