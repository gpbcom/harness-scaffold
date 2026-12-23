from __future__ import annotations

import json
from asyncio import run
from pathlib import Path
from typing import Dict, List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.theme.theme import Theme
from hscaffold.module.ticket.group.planning.planning import TicketGroupPlanning
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.assignee.helpers import console, printed
from tests.module.ticket.group.planning.helpers import PHASES, a_console, init_repository
from tests.module.ticket.plan.planning.helpers import adapter, an_answer, valid_tasks
from tests.module.ticket.run.helpers import git


class TestGroupPlanningWorkflow:
    def _project(self, root: Path) -> List[str]:
        tickets: Dict[str, List[str]] = {"T1.01": [], "T1.02": [], "T1.03": []}
        init_repository(root, tickets)
        graph = {"tickets": {ticket_id: {"deps": [], "size": "S"} for ticket_id in tickets}}
        (root / PHASES / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-m", "Size the tickets")
        return list(tickets)

    def _flow(self, root: Path, screen: TerminalConsole) -> TicketGroupPlanning:
        return TicketGroupPlanning(root, console=screen, adapter=adapter(root, "log", [an_answer(valid_tasks())]))

    def _plan_file(self, root: Path, ticket_id: str) -> TicketPlanFile:
        return TicketPlanFile(root / "docs" / "tickets" / ticket_id)

    def test_one_reference_with_the_quick_workflow_records_quick(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        screen, _ = a_console()

        assert run(self._flow(tmp_path, screen).plan(["T1.01"], "quick")) == ExitCode.SUCCESS

        assert self._plan_file(tmp_path, "T1.01").workflow() == ("quick", "1")
        assert not self._plan_file(tmp_path, "T1.02").exists()

    def test_several_tickets_with_the_thorough_workflow_record_it_in_each_plan(self, tmp_path: Path) -> None:
        tickets = self._project(tmp_path)
        screen, _ = a_console()
        flow = self._flow(tmp_path, screen)

        assert run(flow.plan(["P1"], "thorough")) == ExitCode.SUCCESS

        assert sorted(flow.planned) == tickets
        for ticket_id in tickets:
            recorded = self._plan_file(tmp_path, ticket_id).workflow()
            assert recorded is not None
            assert recorded[0] == "thorough"

    def test_several_small_tickets_with_no_workflow_ask_nothing_and_warn_for_each(self, tmp_path: Path) -> None:
        tickets = self._project(tmp_path)
        screen = console(["quick"] * len(tickets))
        flow = self._flow(tmp_path, screen)

        assert run(flow.plan(["P1"])) == ExitCode.SUCCESS

        output = printed(screen)
        badge = Theme().badge(LineKind.WARNING, True)
        warnings = [line for line in output.splitlines() if line.startswith(badge)]
        assert "(quick/default)" not in output
        assert sorted(flow.planned) == tickets
        for ticket_id in tickets:
            assert self._plan_file(tmp_path, ticket_id).workflow() is None
            assert len([line for line in warnings if ticket_id in line and "quick" in line]) == 1
