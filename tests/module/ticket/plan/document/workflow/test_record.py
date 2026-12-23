from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.engine.orchestrator.pack.file.helpers import smallest_pack, write_pack
from tests.module.ticket.plan.helpers import a_plan, a_task

TITLE = "A title"
PUSH_LINE = "**Push:** 🟡 Awaiting code review"
QUICK_LINE = "**Workflow:** `quick` version 1"


class TestPlanWorkflowRecord:
    def _pack(self, tmp_path: Path, name: str = "quick", version: str = "1") -> WorkflowPack:
        folder = tmp_path / "packs"
        folder.mkdir(exist_ok=True)
        data: Dict[str, JsonValue] = {**smallest_pack(name), "version": version}
        write_pack(folder, data, name)
        return WorkflowPackFile(folder=folder, version="0.1").read(name)

    def _file(self, tmp_path: Path, pack: Optional[WorkflowPack] = None) -> TicketPlanFile:
        folder = tmp_path / "T1.01"
        folder.mkdir(exist_ok=True)
        plan = TicketPlanFile(folder)
        if pack is None:
            plan.write(TITLE, a_plan())
        else:
            plan.write(TITLE, a_plan(), pack)
        return plan

    def _text(self, plan: TicketPlanFile) -> str:
        return plan.path.read_text(encoding="utf-8")

    def test_the_prefix_of_the_workflow_line_is_bold_workflow(self) -> None:
        assert TicketPlanFile.WORKFLOW_PREFIX == "**Workflow:**"

    def test_a_write_with_no_pack_gives_the_text_of_a_write_without_the_argument(self, tmp_path: Path) -> None:
        plan = self._file(tmp_path)
        today = self._text(plan)
        plan.write(TITLE, a_plan(), None)
        assert self._text(plan) == today
        assert TicketPlanFile.WORKFLOW_PREFIX not in today
        assert plan.workflow() is None

    @pytest.mark.parametrize(("name", "version"), [("quick", "1"), ("careful", "2")])
    def test_a_write_with_a_pack_adds_only_its_line_after_the_title(
        self, tmp_path: Path, name: str, version: str
    ) -> None:
        pack = self._pack(tmp_path, name, version)
        plan = self._file(tmp_path)
        today = self._text(plan)
        title = next(line for line in today.splitlines() if line.startswith("# "))
        plan.write(TITLE, a_plan(), pack)
        line = f"**Workflow:** `{name}` version {version}"
        assert self._text(plan) == today.replace(f"{title}\n\n", f"{title}\n\n{line}\n\n", 1)
        assert self._text(plan).index(line) < self._text(plan).index(TicketPlanFile.VIEW_START)

    @pytest.mark.parametrize(("name", "version"), [("quick", "1"), ("careful", "2")])
    def test_the_workflow_is_the_name_and_version_written(self, tmp_path: Path, name: str, version: str) -> None:
        plan = self._file(tmp_path, self._pack(tmp_path, name, version))
        assert plan.workflow() == (name, version)

    def test_a_missing_file_has_no_workflow(self, tmp_path: Path) -> None:
        assert TicketPlanFile(tmp_path).workflow() is None

    def test_a_file_that_cannot_be_read_refuses_to_give_its_workflow(self, tmp_path: Path) -> None:
        (tmp_path / "PLAN.md").write_bytes(b"**Plan:** \x80\x81\n")
        with pytest.raises(SETicketPlanUnreadable):
            TicketPlanFile(tmp_path).workflow()

    def test_a_workflow_line_inside_the_view_is_not_the_workflow(self, tmp_path: Path) -> None:
        plan = self._file(tmp_path)
        plan.write(TITLE, [a_task("K01", brief=QUICK_LINE)])
        assert QUICK_LINE in self._text(plan).splitlines()
        assert plan.workflow() is None

    def test_approving_the_plan_keeps_the_workflow_line(self, tmp_path: Path) -> None:
        plan = self._file(tmp_path, self._pack(tmp_path))
        written = self._text(plan)
        plan.approve()
        assert self._text(plan) == written.replace(plan.awaiting_line(), plan.approved_line(), 1)
        assert plan.approved()
        assert plan.workflow() == ("quick", "1")

    def test_voiding_the_approval_keeps_the_workflow_line(self, tmp_path: Path) -> None:
        plan = self._file(tmp_path, self._pack(tmp_path))
        written = self._text(plan)
        plan.approve()
        plan.void()
        assert self._text(plan) == written
        assert plan.workflow() == ("quick", "1")

    def test_writing_the_push_line_keeps_the_workflow_line(self, tmp_path: Path) -> None:
        plan = self._file(tmp_path, self._pack(tmp_path))
        plan.write_push(PUSH_LINE)
        assert QUICK_LINE in self._text(plan).splitlines()
        assert plan.push() == "AWAITING CODE REVIEW"
        assert plan.workflow() == ("quick", "1")

    def test_the_workflow_line_leaves_the_plan_current_with_the_same_tasks(self, tmp_path: Path) -> None:
        pack = self._pack(tmp_path)
        plan = self._file(tmp_path)
        digest = plan.digest()
        plan.write(TITLE, a_plan(), pack)
        assert plan.current()
        assert plan.tasks() == a_plan()
        assert plan.digest() == digest
        assert [[task.id for task in wave] for wave in plan.waves()] == [["K01", "K02"], ["K03", "K04"], ["K05"]]
