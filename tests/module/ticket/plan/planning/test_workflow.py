from __future__ import annotations

import json
from asyncio import run
from pathlib import Path
from typing import List, Optional, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.theme.theme import Theme
from hscaffold.module.ticket.pack.exception import SETicketPackRefused
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.planning import TicketPlanning
from tests.module.ticket.assignee.helpers import console, printed
from tests.module.ticket.group.planning.helpers import PHASES
from tests.module.ticket.plan.planning.helpers import (
    TICKET,
    adapter,
    an_answer,
    planning,
    project,
    prompts,
    valid_tasks,
)


class TestPlanningWorkflow:
    def _project(self, root: Path, size: str) -> Path:
        folder = project(root)
        graph = {"tickets": {TICKET: {"deps": [], "sprint": "S01", "size": size}}}
        (root / PHASES / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")
        return folder

    def _flow(self, root: Path, screen: TerminalConsole, log: str = "log") -> TicketPlanning:
        return TicketPlanning(root, console=screen, adapter=adapter(root, log, [an_answer(valid_tasks())]))

    def _warnings(self, output: str) -> List[str]:
        badge = Theme().badge(LineKind.WARNING, True)
        return [line for line in output.splitlines() if line.startswith(badge)]

    def test_the_quick_workflow_is_recorded_in_the_plan_and_nothing_is_asked(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, "S")
        screen = console(["default"])

        assert run(self._flow(tmp_path, screen).plan(TICKET, "quick")) == ExitCode.SUCCESS

        assert TicketPlanFile(folder).workflow() == ("quick", "1")
        assert "(quick/default)" not in printed(screen)

    def test_an_m_ticket_with_no_workflow_gets_the_plan_of_today_with_no_workflow_line(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, "M")
        screen = console(["quick"])

        assert run(self._flow(tmp_path, screen).plan(TICKET)) == ExitCode.SUCCESS

        assert TicketPlanFile(folder).workflow() is None
        assert "**Workflow:**" not in (folder / "PLAN.md").read_text(encoding="utf-8")
        assert "(quick/default)" not in printed(screen)

    @pytest.mark.parametrize(("answer", "recorded"), [("", ("quick", "1")), ("default", None)])
    def test_an_s_ticket_records_the_pack_the_person_answers(
        self, tmp_path: Path, answer: str, recorded: Optional[Tuple[str, str]]
    ) -> None:
        folder = self._project(tmp_path, "S")
        screen = console([answer])

        assert run(self._flow(tmp_path, screen).plan(TICKET)) == ExitCode.SUCCESS

        assert "(quick/default)" in printed(screen)
        assert TicketPlanFile(folder).workflow() == recorded

    def test_an_s_ticket_with_no_terminal_is_planned_with_default_and_a_warning_names_quick(
        self, tmp_path: Path
    ) -> None:
        folder = self._project(tmp_path, "S")
        flow, stream = planning(tmp_path, adapter(tmp_path, "log", [an_answer(valid_tasks())]))

        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS

        assert TicketPlanFile(folder).workflow() is None
        assert any("quick" in line for line in self._warnings(stream.getvalue()))

    def test_a_named_pack_that_does_not_exist_is_refused_before_anything_is_made(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, "M")
        flow = self._flow(tmp_path, console([]))

        with pytest.raises(SETicketPackRefused) as refused:
            run(flow.plan(TICKET, "no-such-pack"))

        assert "no-such-pack" in refused.value.cause
        assert not (folder / "PLAN.md").exists()
        assert not (folder / "PROGRESS.md").exists()
        assert not (folder / "tests-evidences" / "planner-facts.md").exists()
        assert prompts(tmp_path, "log", "planner") == []

    def test_a_plan_awaiting_approval_keeps_its_pack_when_another_is_named(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, "M")
        run(self._flow(tmp_path, console([]), "first").plan(TICKET))
        before = (folder / "PLAN.md").read_bytes()
        flow, stream = planning(tmp_path, adapter(tmp_path, "second", [an_answer(valid_tasks())]))

        assert run(flow.plan(TICKET, "quick")) == ExitCode.SUCCESS

        assert (folder / "PLAN.md").read_bytes() == before
        assert prompts(tmp_path, "second", "planner") == []
        assert TICKET in stream.getvalue()
        assert len([line for line in self._warnings(stream.getvalue()) if "keep" in line]) == 1

    def test_a_plan_awaiting_approval_named_with_its_own_pack_gets_no_warning(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, "M")
        run(self._flow(tmp_path, console([]), "first").plan(TICKET))
        before = (folder / "PLAN.md").read_bytes()
        flow, stream = planning(tmp_path, adapter(tmp_path, "second", [an_answer(valid_tasks())]))

        assert run(flow.plan(TICKET, "default")) == ExitCode.SUCCESS

        assert (folder / "PLAN.md").read_bytes() == before
        assert not any("keep" in line for line in self._warnings(stream.getvalue()))
