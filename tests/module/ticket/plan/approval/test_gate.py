from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.exception import (
    SETicketIdInvalid,
    SETicketPlanMissing,
    SETicketPlanNotApproved,
    SETicketPlanStale,
)
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile

HARNESS_YAML = """\
project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
"""
TICKET = "T1.01"
AWAITING = "**Plan:** 🟡 Awaiting approval"
APPROVED = "**Plan:** 🟢 Approved"
BRIEF = "Do the work of K01."


def a_task(task_id: str, agent: str, depends_on: List[str]) -> PlanTask:
    return PlanTask(
        id=task_id,
        title=f"Task {task_id}",
        agent=agent,
        depends_on=depends_on,
        files=[f"src/{task_id.lower()}.py"],
        brief=f"Do the work of {task_id}.",
        done_when=f"The work of {task_id} is done.",
    )


class TestPlanApprovalGate:
    def _project(self, tmp_path: Path) -> Path:
        (tmp_path / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
        return tmp_path

    def _gate(self, root: Path) -> Tuple[PlanApprovalGate, io.StringIO]:
        stream = io.StringIO()
        probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True)
        return PlanApprovalGate(root, console=TerminalConsole(probe=probe)), stream

    def _write(self, root: Path, brief: str = BRIEF) -> TicketPlanFile:
        folder = root / "docs" / "tickets" / TICKET
        folder.mkdir(parents=True, exist_ok=True)
        plan = TicketPlanFile(folder)
        tasks = [a_task("K01", "test-writer", []), a_task("K02", "implementer", ["K01"])]
        plan.write("Sample", tasks)
        if brief != BRIEF:
            path = folder / "PLAN.md"
            self._edit_block(path, brief)
        return plan

    def _edit_block(self, path: Path, brief: str) -> None:
        head, marker, tail = path.read_text(encoding="utf-8").partition("```json")
        path.write_text(head + marker + tail.replace(BRIEF, brief), encoding="utf-8")

    def _approve(self, root: Path) -> Path:
        path = root / "docs" / "tickets" / TICKET / "PLAN.md"
        path.write_text(path.read_text(encoding="utf-8").replace(AWAITING, APPROVED, 1), encoding="utf-8")
        return path

    def _events(self, root: Path, text: str) -> List[str]:
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        return [event for event in progress.events() if text in event]

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {str(path): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}

    def test_a_plan_awaiting_approval_is_refused_and_says_how_to_approve_it(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._write(root)
        before = self._snapshot(root)
        gate, _ = self._gate(root)
        with pytest.raises(SETicketPlanNotApproved) as caught:
            gate.check(TICKET)
        message = str(caught.value)
        assert "not approved" in message
        assert APPROVED in message
        assert self._snapshot(root) == before

    def test_a_missing_plan_is_refused(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        gate, _ = self._gate(root)
        with pytest.raises(SETicketPlanMissing):
            gate.check(TICKET)

    def test_an_approved_and_unchanged_plan_passes_and_is_recorded_once(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._write(root)
        self._approve(root)
        gate, _ = self._gate(root)
        gate.check(TICKET)
        gate.check(TICKET)
        assert len(self._events(root, PlanApprovalGate.APPROVED_EVENT)) == 1

    def test_an_approved_plan_whose_json_block_changed_is_stale_and_its_approval_void(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        plan = self._write(root)
        path = self._approve(root)
        self._edit_block(path, "Do something else.")
        gate, _ = self._gate(root)
        with pytest.raises(SETicketPlanStale):
            gate.check(TICKET)
        assert not plan.approved()
        assert path.read_text(encoding="utf-8").splitlines()[0] == AWAITING
        assert len(self._events(root, PlanApprovalGate.VOID_EVENT)) == 1
        assert self._events(root, PlanApprovalGate.APPROVED_EVENT) == []

    def test_a_new_approval_of_a_plan_written_again_adds_a_second_event(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._write(root)
        path = self._approve(root)
        gate, _ = self._gate(root)
        gate.check(TICKET)
        self._edit_block(path, "Do something else.")
        with pytest.raises(SETicketPlanStale):
            gate.check(TICKET)
        self._write(root)
        self._approve(root)
        gate.check(TICKET)
        assert len(self._events(root, PlanApprovalGate.APPROVED_EVENT)) == 2

    def test_a_plan_edited_in_its_block_and_its_view_after_approval_is_void(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        plan = self._write(root)
        path = self._approve(root)
        gate, _ = self._gate(root)
        gate.check(TICKET)
        plan.write("Sample", [a_task("K01", "test-writer", []), a_task("K02", "implementer", ["K01"])][:1])
        self._approve(root)
        assert plan.current()
        with pytest.raises(SETicketPlanStale):
            gate.check(TICKET)
        assert not plan.approved()
        assert path.read_text(encoding="utf-8").splitlines()[0] == AWAITING
        assert len(self._events(root, PlanApprovalGate.VOID_EVENT)) == 1

    def test_a_brief_edited_in_both_places_before_the_first_check_is_stale(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        plan = self._write(root)
        path = self._approve(root)
        text = path.read_text(encoding="utf-8")
        assert text.count(BRIEF) == 2
        path.write_text(text.replace(BRIEF, "Do something else."), encoding="utf-8")
        gate, _ = self._gate(root)
        with pytest.raises(SETicketPlanStale):
            gate.check(TICKET)
        assert not plan.approved()
        assert len(self._events(root, PlanApprovalGate.VOID_EVENT)) == 1
        assert self._events(root, PlanApprovalGate.APPROVED_EVENT) == []

    def test_answering_for_an_approved_plan_fails_and_says_nothing_was_built(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        self._write(root)
        self._approve(root)
        before = set(self._snapshot(root))
        gate, stream = self._gate(root)
        assert gate.answer(TICKET) == ExitCode.FAILURE
        assert "nothing was built" in stream.getvalue()
        assert set(self._snapshot(root)) - before == {str(root / "docs" / "tickets" / TICKET / "PROGRESS.md")}

    @pytest.mark.parametrize("text", ["", "T1", "1.01", "T1.1", "ticket"])
    def test_an_invalid_ticket_id_is_refused(self, tmp_path: Path, text: str) -> None:
        root = self._project(tmp_path)
        gate, _ = self._gate(root)
        with pytest.raises(SETicketIdInvalid):
            gate.check(text)
