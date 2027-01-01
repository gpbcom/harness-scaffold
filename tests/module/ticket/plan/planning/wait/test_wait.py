from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import ClassVar

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.planning import TicketPlanning
from tests.module.ticket.plan.planning.helpers import (
    TICKET,
    a_task,
    adapter,
    an_answer,
    planning,
    project,
    prompts,
)


class TestPlanningWaits:
    DONE: ClassVar[str] = "T0.01"
    OPEN: ClassVar[str] = "T0.02"
    WARNING: ClassVar[str] = "Task K02 waits for T0.01 in its brief, but T0.01 is already done."

    def _project(self, root: Path) -> Path:
        folder = project(root)
        pushes = {self.DONE: "🟢 Approved", self.OPEN: "🟡 Awaiting code review"}
        for ticket, push in pushes.items():
            path = root / "docs" / "tickets" / ticket / "PLAN.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"**Plan:** 🟢 Approved\n**Push:** {push}\n", encoding="utf-8")
        return folder

    def _answer(self) -> str:
        return an_answer(
            [
                a_task("K01", "test-writer", files=["tests/test_sample.py"]),
                a_task("K02", "implementer", ["K01"], ["src/sample.py"], brief=f"This task waits for {self.DONE}."),
                a_task("K03", "doc-writer", ["K02"], ["README.md"], brief=f"This task waits for {self.OPEN}."),
            ]
        )

    def _warning(self, flow: TicketPlanning) -> str:
        badge = flow.console.theme.badge(LineKind.WARNING, flow.console.probe.is_plain())
        return f"{badge} {self.WARNING}"

    def test_a_brief_waiting_for_a_done_ticket_is_warned_and_the_plan_is_still_written(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path)
        flow, stream = planning(tmp_path, adapter(tmp_path, "log", [self._answer()]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        shown = " ".join(stream.getvalue().split())
        assert self._warning(flow) in shown
        assert shown.index(f"Plan of {TICKET}") < shown.index(self._warning(flow))
        assert len(prompts(tmp_path, "log", "planner")) == 1
        assert TicketPlanFile(folder).exists()

    def test_a_brief_waiting_for_an_open_ticket_prints_no_warning(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        flow, stream = planning(tmp_path, adapter(tmp_path, "log", [self._answer()]))
        run(flow.plan(TICKET))
        shown = " ".join(stream.getvalue().split())
        assert self._warning(flow) in shown
        assert f"waits for {self.OPEN} in its brief" not in shown

    def test_a_plan_awaiting_approval_shown_again_is_warned_again(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        first, _ = planning(tmp_path, adapter(tmp_path, "first", [self._answer()]))
        run(first.plan(TICKET))
        flow, stream = planning(tmp_path, adapter(tmp_path, "second", [self._answer()]))
        assert run(flow.plan(TICKET)) == ExitCode.SUCCESS
        assert prompts(tmp_path, "second", "planner") == []
        assert self._warning(flow) in " ".join(stream.getvalue().split())
