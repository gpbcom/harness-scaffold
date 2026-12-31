from __future__ import annotations

import sys
from asyncio import run
from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from tests.module.ticket.notify.stand_in_program import StandInProgram
from tests.module.ticket.plan.planning.helpers import TICKET, adapter, an_answer, planning, project, valid_tasks


class TestTicketPlanningNotify:
    def _project(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        (root / ".git").mkdir(parents=True)
        project(root)
        return root

    def _plan(self, root: Path, log: str = "log") -> ExitCode:
        flow, _ = planning(root, adapter(root, log, [an_answer(valid_tasks())]))
        return run(flow.plan(TICKET))

    def test_a_plan_awaiting_approval_is_sent_once(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        program = StandInProgram(tmp_path / "program")
        program.configure(root)

        assert self._plan(root, "first") == ExitCode.SUCCESS
        assert self._plan(root, "second") == ExitCode.SUCCESS

        (notification,) = program.notifications()
        assert notification["event"] == "plan-to-approve"
        assert notification["ticket"] == TICKET
        assert notification["skill"] == "tickets-approve"

    def test_without_a_notify_section_no_program_runs(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        program = StandInProgram(tmp_path / "program")

        assert self._plan(root) == ExitCode.SUCCESS
        assert program.notifications() == []
        assert not (root / ".git" / "hscaffold" / "notify").exists()
        assert (root / "docs" / "tickets" / TICKET / "PLAN.md").is_file()

    def test_a_failing_sink_does_not_change_the_plan(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        StandInProgram(tmp_path / "program").configure(root, [sys.executable, "-c", "raise SystemExit(1)"])

        assert self._plan(root) == ExitCode.SUCCESS
        assert (root / "docs" / "tickets" / TICKET / "PLAN.md").is_file()
