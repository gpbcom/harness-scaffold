"""A document agent never runs the full ``checks.py`` (TKT-7): ``guard_git.py`` refuses it.

On 2026-12-24 the ``DOC-PLAN.md`` scribe of T7.05, sent to fix a ``ticket refs`` failure, ran ``ticket_refs.py sync``
then the whole ``checks.py --ticket T7.05``, for 10 minutes 12 seconds. The command below is the one it ran.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Optional

import pytest

from bootstrap_harness.hooks.checks_guard.checks_guard import ChecksGuard
from bootstrap_harness.models.json_types import JsonTypes

HOOKS = Path(__file__).resolve().parents[4] / ".claude" / "hooks"
RAN_ON_T705 = (
    "cd /home/x/harness-scaffold-tickets/T7.05 && python3 .claude/scripts/tickets/ticket_refs.py sync --ticket T7.05; "
    'echo "exit=$?"; python3 .claude/scripts/tickets/checks.py --ticket T7.05 2>&1 | head -40; echo "exit=$?"'
)
REASON = "A document agent never runs the full checks.py."


def bash(command: str, agent_type: str = "") -> JsonTypes.Object:
    payload: JsonTypes.Object = {"tool_name": "Bash", "tool_input": {"command": command}}
    if agent_type:
        payload["agent_type"] = agent_type
        payload["agent_id"] = "a1"
    return payload


def hook_decision(payload: JsonTypes.Object, cwd: Path) -> Optional[str]:
    ran = subprocess.run(
        [sys.executable, str(HOOKS / "guard_git.py")],
        input=json.dumps(payload),
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    if not ran.stdout.strip():
        return None
    output = json.loads(ran.stdout)["hookSpecificOutput"]
    return f"{output['permissionDecision']}: {output['permissionDecisionReason']}"


class TestChecksGuard:
    @pytest.mark.parametrize("agent_type", ["scribe", "doc-writer", "explainer", "ticket-writer", "plugin:scribe"])
    def test_a_document_agent_running_the_full_checks_is_denied(self, agent_type: str) -> None:
        decision = ChecksGuard().decide(bash(RAN_ON_T705, agent_type))
        assert decision is not None
        assert decision.decision == "deny"
        assert decision.reason.startswith(REASON)
        assert "ticket_refs.py sync --ticket <ID>" in decision.reason

    @pytest.mark.parametrize(
        "command",
        [
            "python3 .claude/scripts/tickets/checks.py --ticket T7.05",
            "uv run python3 .claude/scripts/tickets/checks.py --ticket T7.05 --no-reuse",
            "./.claude/scripts/tickets/checks.py --ticket T7.05",
            "timeout 600 python3 /abs/.claude/scripts/tickets/checks.py --ticket T7.05 > out.txt",
            "bash -c 'cd /x && python3 .claude/scripts/tickets/checks.py --ticket T7.05'",
            "python3 .claude/scripts/tickets/checks.py --ticket T7.05 --render-plan; "
            "python3 .claude/scripts/tickets/checks.py --ticket T7.05",
        ],
    )
    def test_every_way_of_running_the_full_checks_is_denied_to_a_scribe(self, command: str) -> None:
        decision = ChecksGuard().decide(bash(command, "scribe"))
        assert decision is not None
        assert decision.decision == "deny"

    @pytest.mark.parametrize(
        "command",
        [
            "python3 .claude/scripts/tickets/ticket_refs.py sync --ticket T7.05",
            "python3 .claude/scripts/tickets/ticket_refs.py check --ticket T7.05",
            "python3 .claude/scripts/tickets/checks.py --ticket T7.05 --render-plan",
            "python3 .claude/scripts/tickets/checks.py --ticket T7.05 --page 0",
            "python3 .claude/scripts/reports/progress.py event --ticket T7.05 --row '| Verify | verifier | ❌ checks |'"
            " --row '| Fix | scribe | checks.py --ticket T7.05 |'",
            'echo "python3 checks.py --ticket T7.05"',
            "grep -n render .claude/scripts/tickets/checks.py",
            "python3 .claude/skills/ticket/scripts/check_plan.py T7.05",
            "echo 'unbalanced",
        ],
    )
    def test_a_scribe_s_fixed_commands_and_readings_are_left_to_the_other_guards(self, command: str) -> None:
        assert ChecksGuard().decide(bash(command, "scribe")) is None

    @pytest.mark.parametrize("agent_type", ["", "verifier", "runner", "implementer"])
    def test_the_main_session_and_the_other_agents_may_run_the_full_checks(self, agent_type: str) -> None:
        assert ChecksGuard().decide(bash(RAN_ON_T705, agent_type)) is None

    def test_a_call_of_another_tool_gets_no_decision(self) -> None:
        payload: JsonTypes.Object = {
            "tool_name": "Read",
            "tool_input": {"file_path": "checks.py"},
            "agent_type": "scribe",
        }
        assert ChecksGuard().decide(payload) is None

    def test_the_bash_hook_denies_the_t7_05_scribe_s_command_and_lets_its_fix_run(self, tmp_path: Path) -> None:
        subprocess.run(["git", "init", "-q", "-b", "feature/tickets"], cwd=tmp_path, check=True)
        denied = hook_decision(bash(RAN_ON_T705, "scribe"), tmp_path)
        assert denied is not None
        assert denied.startswith(f"deny: {REASON}")
        sync = "python3 .claude/scripts/tickets/ticket_refs.py sync --ticket T7.05"
        assert hook_decision(bash(sync, "scribe"), tmp_path) is None
        assert hook_decision(bash(RAN_ON_T705, "verifier"), tmp_path) is None
