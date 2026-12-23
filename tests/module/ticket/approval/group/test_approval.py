from __future__ import annotations

import io
import json
import re
from asyncio import run
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.module.ticket.approval.exception import SEApprovalByAgent
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from hscaffold.module.ticket.group.approval.approval import TicketGroupApproval
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.lifecycle.identity.team_host import TeamHost
from tests.module.ticket.group.planning.helpers import init_repository, write_plan

TICKETS: Dict[str, List[str]] = {"T1.01": [], "T1.02": []}
TEAM = {
    "people": [
        {"id": "ana", "name": "Ana Martin", "git-account": "ana-martin", "roles": ["lead"]},
        {"id": "ben", "name": "Ben Stone", "git-account": "ben-stone", "roles": ["developer"]},
    ],
    "roles": [{"name": "lead"}, {"name": "developer"}],
    "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["lead"]},
}
TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")


class TestGroupApproval:
    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "modules": {"tickets": True},
                "team": TEAM,
            }
        )

    def _project(self, root: Path) -> HarnessConfig:
        init_repository(root, TICKETS)
        config = self._config()
        HarnessConfigFile().write(config, root / "harness.yaml")
        return config

    def _console(
        self, answers: str, environment: Optional[Dict[str, str]] = None
    ) -> Tuple[TerminalConsole, io.StringIO]:
        stream = io.StringIO()
        probe = ModeProbe(environment=environment or {}, plain=True, stdout=stream, stdin=io.StringIO(answers))
        return TerminalConsole(probe), stream

    def _flow(
        self,
        root: Path,
        config: HarnessConfig,
        login: str,
        answers: str = "yes\n",
        environment: Optional[Dict[str, str]] = None,
    ) -> Tuple[TicketGroupApproval, io.StringIO]:
        console, stream = self._console(answers, environment)
        host = TeamHost.holding(
            GitAccount.model_validate({"login": login}),
            {login: GitAccount.model_validate({"login": login})},
        )(GitConfig.model_validate({"host": "github"}))
        guard = ApprovalGuard(root, config, console, adapter=host)
        return TicketGroupApproval(root, console=console, guard=guard), stream

    def _folder(self, root: Path, ticket_id: str = "T1.01") -> Path:
        return root / "docs" / "tickets" / ticket_id

    def _records(self, root: Path, ticket_id: str = "T1.01") -> List[Dict[str, str]]:
        return json.loads((self._folder(root, ticket_id) / "approvals.json").read_text(encoding="utf-8"))

    def test_a_person_without_the_named_role_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        config = self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        flow, stream = self._flow(tmp_path, config, "ben-stone")
        code = run(flow.approve(["T1.01"]))
        assert code == ExitCode.FAILURE
        assert "lead" in flow.refused["T1.01"]
        assert flow.approved == []
        output = stream.getvalue()
        assert "ana (lead)" in output
        assert "T1.01" in output
        assert not TicketPlanFile(self._folder(tmp_path)).approved()
        assert not (self._folder(tmp_path) / "approvals.json").exists()
        progress = self._folder(tmp_path) / "PROGRESS.md"
        assert not progress.exists() or "Plan approved" not in progress.read_text(encoding="utf-8")

    def test_the_named_person_approves_and_the_record_and_event_say_who(self, tmp_path: Path) -> None:
        config = self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        digest = TicketPlanFile(self._folder(tmp_path)).digest()
        flow, stream = self._flow(tmp_path, config, "ana-martin")
        code = run(flow.approve(["T1.01"]))
        assert code == ExitCode.SUCCESS
        assert flow.approved == ["T1.01"]
        assert TicketPlanFile(self._folder(tmp_path)).approved()
        records = self._records(tmp_path)
        assert len(records) == 1
        assert records[0]["person"] == "ana"
        assert records[0]["role"] == "lead"
        assert records[0]["subject"] == "T1.01"
        assert records[0]["subject-hash"] == "sha256:" + digest
        assert TIME.fullmatch(records[0]["at"])
        progress = (self._folder(tmp_path) / "PROGRESS.md").read_text(encoding="utf-8")
        assert f"Plan approved by ana (lead) at {records[0]['at']} (graph {digest})" in progress
        assert "T1.01: plan approved by ana (lead)" in stream.getvalue()

    def test_a_voided_plan_approved_again_adds_a_second_record_and_keeps_the_first(self, tmp_path: Path) -> None:
        config = self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        first_flow, _ = self._flow(tmp_path, config, "ana-martin")
        run(first_flow.approve(["T1.01"]))
        first = self._records(tmp_path)[0]
        TicketPlanFile(self._folder(tmp_path)).void()
        second_flow, _ = self._flow(tmp_path, config, "ana-martin")
        assert run(second_flow.approve(["T1.01"])) == ExitCode.SUCCESS
        records = self._records(tmp_path)
        assert len(records) == 2
        assert records[0] == first

    def test_a_plan_changed_after_its_view_is_refused_and_nothing_is_recorded(self, tmp_path: Path) -> None:
        config = self._project(tmp_path)
        write_plan(tmp_path, "T1.01", stale=True)
        flow, _ = self._flow(tmp_path, config, "ana-martin")
        code = run(flow.approve(["T1.01"]))
        assert code == ExitCode.FAILURE
        assert flow.refused == {"T1.01": TicketGroupApproval.STALE_PROBLEM}
        assert not TicketPlanFile(self._folder(tmp_path)).approved()
        assert not (self._folder(tmp_path) / "approvals.json").exists()

    def test_an_agent_is_refused_before_any_question_or_file(self, tmp_path: Path) -> None:
        config = self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        before = (self._folder(tmp_path) / "PLAN.md").read_bytes()
        flow, stream = self._flow(tmp_path, config, "ana-martin", environment={"HSCAFFOLD_AGENT": "1"})
        with pytest.raises(SEApprovalByAgent):
            run(flow.approve(["T1.01"]))
        assert "Approve the plans of" not in stream.getvalue()
        assert (self._folder(tmp_path) / "PLAN.md").read_bytes() == before
        assert not (self._folder(tmp_path) / "approvals.json").exists()
        assert not (self._folder(tmp_path) / "PROGRESS.md").exists()

    def test_a_record_that_cannot_be_written_leaves_the_line_unchanged(self, tmp_path: Path) -> None:
        config = self._project(tmp_path)
        write_plan(tmp_path, "T1.01")
        (self._folder(tmp_path) / "approvals.json").mkdir()
        flow, _ = self._flow(tmp_path, config, "ana-martin")
        code = run(flow.approve(["T1.01"]))
        assert code == ExitCode.FAILURE
        assert "T1.01" in flow.refused
        assert flow.approved == []
        assert not TicketPlanFile(self._folder(tmp_path)).approved()
