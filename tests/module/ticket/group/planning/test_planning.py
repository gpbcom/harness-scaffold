from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.group.exception import SETicketGroupReferenceUnknown
from hscaffold.module.ticket.group.planning.planning import TicketGroupPlanning
from tests.module.ticket.group.planning.helpers import (
    a_console,
    init_repository,
    merge_ticket,
    snapshot,
    write_plan,
)
from tests.module.ticket.plan.planning.helpers import adapter, an_answer, valid_tasks

TICKETS: Dict[str, List[str]] = {"T1.01": [], "T1.02": [], "T1.03": []}
ALL = ["T1.01", "T1.02", "T1.03"]


class TestTicketGroupPlanning:
    def _plan(self, root: Path, refs: List[str]) -> Tuple[TicketGroupPlanning, ExitCode, str]:
        console, stream = a_console()
        tool = adapter(root, "log", [an_answer(valid_tasks())])
        flow = TicketGroupPlanning(root, console=console, adapter=tool)
        code = run(flow.plan(refs))
        return flow, code, stream.getvalue()

    def _plan_file(self, root: Path, ticket_id: str) -> Path:
        return root / "docs" / "tickets" / ticket_id / "PLAN.md"

    def test_three_tickets_with_no_plan_are_planned_and_each_announced(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        flow, code, output = self._plan(tmp_path, ["P1"])
        assert code == ExitCode.SUCCESS
        assert sorted(flow.planned) == ALL
        assert flow.kept == []
        assert flow.left_out == []
        assert flow.failed == []
        for ticket_id in ALL:
            assert TicketGroupPlanning.BEING_WRITTEN_LINE.format(ticket=ticket_id) in output
            assert self._plan_file(tmp_path, ticket_id).is_file()

    def test_a_ticket_with_a_plan_is_kept_with_its_plan_unchanged(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        write_plan(tmp_path, "T1.02", brief="A brief the planner would not write.")
        before = self._plan_file(tmp_path, "T1.02").read_bytes()
        flow, code, output = self._plan(tmp_path, ["P1"])
        assert code == ExitCode.SUCCESS
        assert flow.kept == ["T1.02"]
        assert sorted(flow.planned) == ["T1.01", "T1.03"]
        assert TicketGroupPlanning.KEPT_LINE.format(ticket="T1.02") in output
        assert TicketGroupPlanning.BEING_WRITTEN_LINE.format(ticket="T1.02") not in output
        assert self._plan_file(tmp_path, "T1.02").read_bytes() == before

    def test_a_done_ticket_is_left_out_and_gets_no_plan(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        merge_ticket(tmp_path, "T1.02")
        flow, code, output = self._plan(tmp_path, ["P1"])
        assert code == ExitCode.SUCCESS
        assert flow.left_out == ["T1.02"]
        assert sorted(flow.planned) == ["T1.01", "T1.03"]
        assert TicketGroupPlanning.LEFT_OUT_LINE.format(ticket="T1.02") in output
        assert not self._plan_file(tmp_path, "T1.02").exists()

    def test_a_second_call_plans_nothing_and_changes_no_plan(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        self._plan(tmp_path, ["P1"])
        before = {ticket_id: self._plan_file(tmp_path, ticket_id).read_bytes() for ticket_id in ALL}
        flow, code, output = self._plan(tmp_path, ["P1"])
        assert code == ExitCode.SUCCESS
        assert flow.planned == []
        assert sorted(flow.kept) == ALL
        assert "plan being written" not in output
        assert {ticket_id: self._plan_file(tmp_path, ticket_id).read_bytes() for ticket_id in ALL} == before

    def test_one_ticket_id_goes_to_the_ticket_planning_unchanged(self, tmp_path: Path) -> None:
        init_repository(tmp_path, TICKETS)
        flow, code, output = self._plan(tmp_path, ["T1.01"])
        assert code == ExitCode.SUCCESS
        assert self._plan_file(tmp_path, "T1.01").is_file()
        assert not self._plan_file(tmp_path, "T1.02").exists()
        assert flow.planned == []
        assert flow.kept == []
        assert flow.left_out == []
        assert "plan being written" not in output

    @pytest.mark.parametrize("refs", [["T1.01", "T9.99"], ["P1", "P7"], ["T1.01", "nonsense"]])
    def test_an_unknown_reference_raises_and_writes_no_file(self, tmp_path: Path, refs: List[str]) -> None:
        init_repository(tmp_path, TICKETS)
        console, _ = a_console()
        tool = adapter(tmp_path, "log", [an_answer(valid_tasks())])
        flow = TicketGroupPlanning(tmp_path, console=console, adapter=tool)
        before = snapshot(tmp_path)
        with pytest.raises(SETicketGroupReferenceUnknown):
            run(flow.plan(refs))
        assert snapshot(tmp_path) == before
