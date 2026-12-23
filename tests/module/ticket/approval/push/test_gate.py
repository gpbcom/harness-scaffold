from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.module.ticket.approval.exception import SEApprovalNotNamed
from hscaffold.module.ticket.approval.guard import ApprovalGuard
from hscaffold.module.ticket.push.approval.exception import SETicketPushRefused
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from tests.module.lifecycle.identity.team_host import TeamHost
from tests.module.ticket.push.approval.gate.helpers import a_console, a_plan, events, write_push_line
from tests.module.ticket.run.helpers import TICKET, a_config

TEAM = {
    "people": [
        {"id": "ana", "name": "Ana Martin", "git-account": "ana-martin", "roles": ["lead"]},
        {"id": "ben", "name": "Ben Stone", "git-account": "ben-stone", "roles": ["developer"]},
    ],
    "roles": [{"name": "lead"}, {"name": "developer"}],
    "approvers": {"plan": ["lead"], "push": ["lead"], "release": ["lead"]},
}
PUSH_EVENT = re.compile(r"^Push approved by ana \(lead\) at \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


class TestPushGate:
    def _config(self) -> HarnessConfig:
        values = a_config().model_dump(by_alias=True, mode="json", exclude_none=True)
        values["team"] = TEAM
        return HarnessConfig.model_validate(values)

    def _host(self, login: str) -> TeamHost:
        account = GitAccount.model_validate({"login": login, "kind": "person"})
        return TeamHost.holding(account, {login: account})(GitConfig.model_validate({"host": "github"}))

    def _gate(self, root: Path, host: TeamHost, agent: bool = False) -> PushApprovalGate:
        console = a_console(agent)
        guard = ApprovalGuard(root, self._config(), console, adapter=host)
        return PushApprovalGate(root, console=console, guard=guard)

    def _records(self, root: Path) -> List[Dict[str, str]]:
        path = root / "docs" / "tickets" / TICKET / "approvals.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

    def _push_events(self, root: Path) -> List[str]:
        return events(root, PushApprovalGate.APPROVED_EVENT)

    def test_a_line_approved_by_a_person_not_named_is_refused_and_leaves_no_trace(self, tmp_path: Path) -> None:
        plan = a_plan(tmp_path)
        write_push_line(plan, approved=True)
        line = plan.push()
        with pytest.raises(SEApprovalNotNamed):
            asyncio.run(self._gate(tmp_path, self._host("ben-stone")).check(TICKET, True))
        assert self._push_events(tmp_path) == []
        assert self._records(tmp_path) == []
        assert plan.push() == line

    def test_a_line_approved_by_a_named_person_is_accepted_and_recorded_with_that_person(self, tmp_path: Path) -> None:
        plan = a_plan(tmp_path)
        write_push_line(plan, approved=True)
        assert asyncio.run(self._gate(tmp_path, self._host("ana-martin")).check(TICKET, True)) is True
        records = self._records(tmp_path)
        assert len(records) == 1
        assert records[0]["kind"] == "push"
        assert records[0]["person"] == "ana"
        assert records[0]["role"] == "lead"
        assert records[0]["subject"] == TICKET
        assert records[0]["subject-hash"] == "sha256:" + plan.digest()
        found = self._push_events(tmp_path)
        assert len(found) == 1
        assert PUSH_EVENT.match(found[0])

    def test_a_second_check_asks_the_host_nothing_and_adds_nothing(self, tmp_path: Path) -> None:
        write_push_line(a_plan(tmp_path), approved=True)
        host = self._host("ana-martin")
        gate = self._gate(tmp_path, host)
        assert asyncio.run(gate.check(TICKET, True)) is True
        calls = list(host.calls)
        assert asyncio.run(gate.check(TICKET, True)) is True
        assert host.calls == calls
        assert len(self._records(tmp_path)) == 1
        assert len(self._push_events(tmp_path)) == 1

    def test_a_covering_record_passes_with_no_host_call(self, tmp_path: Path) -> None:
        plan = a_plan(tmp_path)
        write_push_line(plan, approved=True)
        record = {
            "kind": "push",
            "subject": TICKET,
            "person": "ana",
            "role": "lead",
            "at": "2026-12-03T10:42:00Z",
            "account": "ana-martin",
            "subject-hash": "sha256:" + plan.digest(),
        }
        folder = tmp_path / "docs" / "tickets" / TICKET
        (folder / "approvals.json").write_text(json.dumps([record]), encoding="utf-8")
        host = self._host("ben-stone")
        assert asyncio.run(self._gate(tmp_path, host).check(TICKET, True)) is True
        assert host.calls == []
        assert self._records(tmp_path) == [record]
        assert self._push_events(tmp_path) == ["Push approved by ana (lead) at 2026-12-03T10:42:00Z"]

    def test_a_line_written_by_an_agent_is_still_refused(self, tmp_path: Path) -> None:
        write_push_line(a_plan(tmp_path), approved=True)
        with pytest.raises(SETicketPushRefused):
            asyncio.run(self._gate(tmp_path, self._host("ana-martin"), agent=True).check(TICKET, True))
        assert self._records(tmp_path) == []

    def test_an_incomplete_ticket_still_returns_false(self, tmp_path: Path) -> None:
        write_push_line(a_plan(tmp_path), approved=True)
        host = self._host("ana-martin")
        assert asyncio.run(self._gate(tmp_path, host).check(TICKET, False)) is False
        assert host.calls == []
        assert self._records(tmp_path) == []
