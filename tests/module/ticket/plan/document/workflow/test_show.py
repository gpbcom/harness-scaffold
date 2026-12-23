from __future__ import annotations

# Standard library imports
import io
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.engine.orchestrator.pack.file.helpers import smallest_pack, write_pack
from tests.module.ticket.plan.helpers import a_plan

TITLE = "Open and plan a ticket"
LOCATION = "docs/tickets/T1.01/PLAN.md"


class TestPlanWorkflowView:
    def _pack(self, tmp_path: Path, name: str, version: str) -> WorkflowPack:
        folder = tmp_path / "packs"
        folder.mkdir(exist_ok=True)
        data: Dict[str, JsonValue] = {**smallest_pack(name), "version": version}
        write_pack(folder, data, name)
        return WorkflowPackFile(folder=folder, version="0.1").read(name)

    def _show(self, tmp_path: Path, pack: Optional[WorkflowPack] = None) -> List[str]:
        folder = tmp_path / "T1.01"
        folder.mkdir(exist_ok=True)
        stream = io.StringIO()
        probe = ModeProbe(environment={}, stdout=stream, plain=True)
        plan = TicketPlanFile(folder, console=TerminalConsole(probe=probe))
        if pack is None:
            plan.write(TITLE, a_plan())
        else:
            plan.write(TITLE, a_plan(), pack)
        plan.show(TITLE, LOCATION, [], [])
        return stream.getvalue().splitlines()

    @pytest.mark.parametrize(("name", "version"), [("quick", "1"), ("careful", "2")])
    def test_the_pack_is_named_right_after_the_plan_and_push_line(
        self, tmp_path: Path, name: str, version: str
    ) -> None:
        lines = self._show(tmp_path, self._pack(tmp_path, name, version))
        status = next(number for number, line in enumerate(lines) if "Plan: " in line and "Push: " in line)
        assert lines[status + 1].strip() == f"Workflow: {name} {version}"

    def test_the_workflow_line_is_the_only_change_to_the_output(self, tmp_path: Path) -> None:
        today = self._show(tmp_path)
        lines = self._show(tmp_path, self._pack(tmp_path, "quick", "1"))
        assert [line for line in lines if "Workflow:" not in line] == today
        assert len(lines) == len(today) + 1

    def test_a_plan_written_without_a_pack_prints_no_workflow_line(self, tmp_path: Path) -> None:
        lines = self._show(tmp_path)
        assert any("Plan: AWAITING APPROVAL" in line for line in lines)
        assert not any("Workflow" in line for line in lines)
