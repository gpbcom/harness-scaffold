from __future__ import annotations

import asyncio
import io
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.ticket.approval.exception import SEApprovalByAgent, SEApprovalNotNamed
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from hscaffold.module.ticket.exception import SETicketPlanStale
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.lifecycle.identity.team_host import TeamHost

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
TEAM_YAML = """\
team:
  people:
    - {id: ana, name: Ana Martin, git-account: ana-gh, roles: [lead]}
    - {id: ben, name: Ben Stone, git-account: ben-gh, roles: [developer]}
  roles:
    - {name: lead}
    - {name: developer}
  approvers:
    plan: [lead]
    push: [lead]
    release: [lead]
"""
TICKET = "T1.01"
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
        interface=f"The interface of {task_id}." if agent == "test-writer" else "",
    )


class TestPlanGate:
    def _project(self, root: Path, team: bool = True) -> Path:
        (root / "harness.yaml").write_text(HARNESS_YAML + (TEAM_YAML if team else ""), encoding="utf-8")
        folder = root / "docs" / "tickets" / TICKET
        folder.mkdir(parents=True)
        plan = TicketPlanFile(folder)
        plan.write("Sample", [a_task("K00", "test-writer", []), a_task("K01", "implementer", ["K00"])])
        path = folder / "PLAN.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace(plan.awaiting_line(), plan.approved_line(), 1), encoding="utf-8"
        )
        return folder

    def _console(self, agent: bool = False) -> TerminalConsole:
        environment = {"NO_COLOR": "1"}
        if agent:
            environment["HSCAFFOLD_AGENT"] = "1"
        probe = ModeProbe(environment=environment, stdout=io.StringIO(), stdin=io.StringIO(""), non_interactive=True)
        return TerminalConsole(probe=probe)

    def _gate(self, root: Path, login: str, agent: bool = False) -> Tuple[PlanApprovalGate, TeamHost]:
        console = self._console(agent)
        host = TeamHost.holding(current=GitAccount.model_validate({"login": login}), accounts=True)(
            GitConfig.model_validate({"host": "github"})
        )
        config = HarnessConfigFile().load(root / "harness.yaml")
        guard = ApprovalGuard(root, config, console, adapter=host)
        return PlanApprovalGate(root, console=console, guard=guard), host

    def _events(self, folder: Path, text: str) -> List[str]:
        return [event for event in TicketProgressFile(folder).events() if text in event]

    def _records(self, folder: Path) -> List[Dict[str, str]]:
        return json.loads((folder / "approvals.json").read_text(encoding="utf-8"))

    def test_a_line_written_by_a_person_not_named_is_refused_and_leaves_no_trace(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path)
        gate, _ = self._gate(tmp_path, "ben-gh")
        line = (folder / "PLAN.md").read_text(encoding="utf-8").splitlines()[0]
        with pytest.raises(SEApprovalNotNamed):
            asyncio.run(gate.check(TICKET))
        assert self._events(folder, PlanApprovalGate.APPROVED_EVENT) == []
        assert not (folder / "approvals.json").exists()
        assert (folder / "PLAN.md").read_text(encoding="utf-8").splitlines()[0] == line

    def test_a_line_written_by_a_named_person_is_recorded_with_its_author(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path)
        gate, _ = self._gate(tmp_path, "ana-gh")
        asyncio.run(gate.check(TICKET))
        digest = TicketPlanFile(folder).digest()
        records = self._records(folder)
        assert len(records) == 1
        assert records[0]["kind"] == "plan"
        assert records[0]["subject"] == TICKET
        assert records[0]["person"] == "ana"
        assert records[0]["role"] == "lead"
        assert records[0]["subject-hash"] == "sha256:" + digest
        events = self._events(folder, PlanApprovalGate.APPROVED_EVENT)
        assert len(events) == 1
        assert re.fullmatch(
            re.escape("Plan approved by ana (lead) at ") + r".+" + re.escape(f" (graph {digest})"), events[0]
        )

    def test_a_second_check_adds_nothing(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path)
        gate, _ = self._gate(tmp_path, "ana-gh")
        asyncio.run(gate.check(TICKET))
        asyncio.run(gate.check(TICKET))
        assert len(self._records(folder)) == 1
        assert len(self._events(folder, PlanApprovalGate.APPROVED_EVENT)) == 1

    def test_an_existing_covering_record_passes_without_asking_the_host(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path)
        digest = TicketPlanFile(folder).digest()
        record = {
            "kind": "plan",
            "subject": TICKET,
            "person": "ana",
            "role": "lead",
            "at": "2026-12-03T10:42:00Z",
            "account": "ana-gh",
            "subject-hash": "sha256:" + digest,
        }
        (folder / "approvals.json").write_text(json.dumps([record]), encoding="utf-8")
        gate, host = self._gate(tmp_path, "ben-gh")
        asyncio.run(gate.check(TICKET))
        assert host.calls == []
        events = self._events(folder, PlanApprovalGate.APPROVED_EVENT)
        assert events == [f"Plan approved by ana (lead) at 2026-12-03T10:42:00Z (graph {digest})"]
        assert len(self._records(folder)) == 1

    def test_an_agent_without_a_covering_record_is_refused(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path)
        gate, _ = self._gate(tmp_path, "ana-gh", agent=True)
        with pytest.raises(SEApprovalByAgent):
            asyncio.run(gate.check(TICKET))
        assert self._events(folder, PlanApprovalGate.APPROVED_EVENT) == []
        assert not (folder / "approvals.json").exists()

    def test_a_plan_changed_after_its_view_is_still_stale(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path)
        path = folder / "PLAN.md"
        head, marker, tail = path.read_text(encoding="utf-8").partition("```json")
        path.write_text(head + marker + tail.replace(BRIEF, "Do something else."), encoding="utf-8")
        gate, _ = self._gate(tmp_path, "ana-gh")
        with pytest.raises(SETicketPlanStale):
            asyncio.run(gate.check(TICKET))
        assert not (folder / "approvals.json").exists()

    def test_a_project_without_a_team_records_the_event_as_before(self, tmp_path: Path) -> None:
        folder = self._project(tmp_path, team=False)
        gate, _ = self._gate(tmp_path, "ana-gh")
        asyncio.run(gate.check(TICKET))
        digest = TicketPlanFile(folder).digest()
        assert self._events(folder, PlanApprovalGate.APPROVED_EVENT) == [f"Plan approved (graph {digest})"]
        assert not (folder / "approvals.json").exists()

    def test_the_approval_kind_for_plans_is_plan(self) -> None:
        assert ApprovalKind.PLAN.value == "plan"
