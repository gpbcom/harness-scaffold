from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional

import pytest

from bootstrap_harness.hooks.approval_guard.approval_guard import ApprovalGuard
from bootstrap_harness.models.json_types import JsonTypes

LINE = "**Plan:** 🟢 Approved"
AWAITING = "**Plan:** 🟡 Awaiting approval"
APPROVE = "python3 .claude/scripts/tickets/tickets.py approve E9.1"
READ_ONLY = "grep -qx '\\*\\*Plan:\\*\\* 🟢 Approved' docs/tickets/T9.01/PLAN.md"
AGENT_REASON = "An agent never approves a plan"
LINE_REASON = "Only the person writes the approval line"
HOOKS = Path(__file__).resolve().parents[4] / ".claude" / "hooks"


def plan_path(base: Path, name: str = "PLAN.md") -> Path:
    return base / "docs" / "tickets" / "T9.01" / name


def bash(command: str, **extra: str) -> JsonTypes.Object:
    return {"tool_name": "Bash", "tool_input": {"command": command}, **extra}


def edit(path: Path, old: str, new: str) -> JsonTypes.Object:
    return {"tool_name": "Edit", "tool_input": {"file_path": str(path), "old_string": old, "new_string": new}}


def write(path: Path, content: str) -> JsonTypes.Object:
    return {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": content}}


def run_hook(name: str, payload: JsonTypes.Object, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HOOKS / name)], input=json.dumps(payload), cwd=cwd, capture_output=True, text=True
    )


def decision_of(result: subprocess.CompletedProcess[str]) -> Optional[str]:
    return json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=tmp_path, check=True)
    return tmp_path


class TestApprovalGuard:
    @pytest.mark.parametrize("extra", [{"agent_id": "a1"}, {"agent_type": "worker"}])
    def test_a_subagent_running_tickets_approve_is_denied(self, extra: Dict[str, str]) -> None:
        decision = ApprovalGuard().decide(bash(APPROVE, **extra))
        assert decision is not None
        assert decision.decision == "deny"
        assert decision.reason.startswith(AGENT_REASON)

    def test_the_main_session_running_tickets_approve_is_left_to_the_git_guard(self) -> None:
        assert ApprovalGuard().decide(bash(APPROVE)) is None

    def test_an_edit_adding_the_approval_line_is_denied_in_a_subagent_and_in_the_main_session(
        self, tmp_path: Path
    ) -> None:
        payload = edit(plan_path(tmp_path), AWAITING, LINE)
        for extra in ({}, {"agent_id": "a1"}):
            decision = ApprovalGuard().decide({**payload, **extra})
            assert decision is not None
            assert decision.decision == "deny"
            assert decision.reason.startswith(LINE_REASON)

    def test_an_edit_whose_old_string_already_holds_the_line_is_allowed(self, tmp_path: Path) -> None:
        payload = edit(plan_path(tmp_path), LINE, f"{LINE}\n**Push:** 🟡 Awaiting code review")
        assert ApprovalGuard().decide(payload) is None

    def test_a_write_of_the_line_is_denied_when_the_file_does_not_exist(self, tmp_path: Path) -> None:
        decision = ApprovalGuard().decide(write(plan_path(tmp_path), f"# Plan\n{LINE}\n"))
        assert decision is not None
        assert decision.decision == "deny"
        assert decision.reason.startswith(LINE_REASON)

    def test_a_write_of_the_line_is_denied_when_the_file_lacks_it(self, tmp_path: Path) -> None:
        path = plan_path(tmp_path)
        path.parent.mkdir(parents=True)
        path.write_text(f"{AWAITING}\n", encoding="utf-8")
        decision = ApprovalGuard().decide(write(path, f"{LINE}\n"))
        assert decision is not None
        assert decision.decision == "deny"

    def test_a_write_of_the_line_is_allowed_when_the_file_already_holds_it(self, tmp_path: Path) -> None:
        path = plan_path(tmp_path)
        path.parent.mkdir(parents=True)
        path.write_text(f"{LINE}\n", encoding="utf-8")
        assert ApprovalGuard().decide(write(path, f"{LINE}\nmore\n")) is None

    def test_a_multi_edit_with_one_edit_adding_the_line_is_denied(self, tmp_path: Path) -> None:
        edits: List[Dict[str, str]] = [
            {"old_string": "a", "new_string": "b"},
            {"old_string": AWAITING, "new_string": LINE},
        ]
        payload: JsonTypes.Object = {
            "tool_name": "MultiEdit",
            "tool_input": {"file_path": str(plan_path(tmp_path)), "edits": edits},
        }
        decision = ApprovalGuard().decide(payload)
        assert decision is not None
        assert decision.decision == "deny"

    @pytest.mark.parametrize(
        "payload_of",
        [
            lambda base: edit(plan_path(base, "TICKET.md"), AWAITING, LINE),
            lambda base: write(plan_path(base, "TICKET.md"), LINE),
            lambda base: write(plan_path(base), f"{AWAITING}\n"),
        ],
    )
    def test_other_writes_are_allowed(self, tmp_path: Path, payload_of: Callable[[Path], JsonTypes.Object]) -> None:
        assert ApprovalGuard().decide(payload_of(tmp_path)) is None

    def test_a_command_that_only_reads_the_line_is_allowed(self) -> None:
        assert ApprovalGuard().decide(bash(READ_ONLY, agent_id="a1")) is None

    @pytest.mark.parametrize("payload", [{}, {"tool_name": "Bash"}, {"tool_name": "Edit", "tool_input": {}}])
    def test_a_malformed_payload_gives_none(self, payload: JsonTypes.Object) -> None:
        assert ApprovalGuard().decide(payload) is None

    def test_guard_git_denies_a_subagent_approve_and_exits_zero(self, repo: Path) -> None:
        result = run_hook("guard_git.py", bash(APPROVE, agent_id="a1"), repo)
        assert result.returncode == 0
        assert decision_of(result) == "deny"

    def test_guard_git_still_asks_the_person_in_the_main_session(self, repo: Path) -> None:
        result = run_hook("guard_git.py", bash(APPROVE), repo)
        assert result.returncode == 0
        assert decision_of(result) == "ask"

    def test_guard_ownership_denies_an_edit_adding_the_approval_line_and_exits_zero(self, repo: Path) -> None:
        result = run_hook("guard_ownership.py", edit(plan_path(repo), AWAITING, LINE), repo)
        assert result.returncode == 0
        assert decision_of(result) == "deny"
