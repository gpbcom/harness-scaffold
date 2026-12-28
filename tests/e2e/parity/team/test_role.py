from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Callable

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookMode, HookName, HookVerdict
from hscaffold.module.rule.hook.flow import HookFlow
from hscaffold.module.rule.hook.guard.role.role import GuardRoleHook


class TestRoleParity:
    @pytest.mark.parametrize(
        "command",
        [
            "gh pr merge 12 --squash",
            "gh pr ready 12",
            "gh project item-edit --id card",
            "gh workflow run deploy.yml",
            "kubectl apply -f service.yaml",
            "cd infra && terraform apply",
        ],
    )
    def test_no_role_merges_moves_a_card_or_deploys(self, role_call: Callable[..., HookDecision], command: str) -> None:
        """Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."""
        assert role_call("backend-engineer", "Bash", command).verdict == HookVerdict.REFUSE

    @pytest.mark.xfail(
        strict=True, reason="The engine lacks a refusal of removing the needs-maintainer-approval label."
    )
    @pytest.mark.parametrize("target", ["pr", "issue"])
    def test_no_role_removes_the_maintainer_approval_label(
        self, role_call: Callable[..., HookDecision], target: str
    ) -> None:
        """Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."""
        command = f"gh {target} edit 12 --remove-label needs-maintainer-approval"

        assert role_call("release-engineer", "Bash", command).verdict == HookVerdict.REFUSE

    @pytest.mark.parametrize(
        ("role", "tool"),
        [("architect", "Write"), ("architect", "Bash"), ("code-reviewer", "Edit"), ("release-engineer", "Write")],
    )
    def test_a_tool_outside_the_record_of_a_role_is_refused(
        self, role_call: Callable[..., HookDecision], role: str, tool: str
    ) -> None:
        """Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."""
        command = "git log" if tool == "Bash" else None

        assert role_call(role, tool, command).verdict == HookVerdict.REFUSE

    def test_the_code_reviewer_runs_its_read_only_commands(self, role_call: Callable[..., HookDecision]) -> None:
        """Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."""
        assert role_call("code-reviewer", "Bash", "git diff HEAD && git log -1").verdict == HookVerdict.ALLOW

    @pytest.mark.parametrize(
        "command", ["rm -rf src", "git diff && rm -rf src", "git push origin develop", "git log $(rm -r src)"]
    )
    def test_the_code_reviewer_runs_no_other_command(
        self, role_call: Callable[..., HookDecision], command: str
    ) -> None:
        """Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."""
        assert role_call("code-reviewer", "Bash", command).verdict == HookVerdict.REFUSE

    @pytest.mark.xfail(strict=True, reason="The engine lacks a refusal of a write through an allowed command.")
    @pytest.mark.parametrize("command", ["git diff > src/app.py", "git log --output=src/app.py"])
    def test_the_code_reviewer_writes_nothing_through_an_allowed_command(
        self, role_call: Callable[..., HookDecision], command: str
    ) -> None:
        """Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."""
        assert role_call("code-reviewer", "Bash", command).verdict == HookVerdict.REFUSE

    @pytest.mark.parametrize("role", [None, "maintainer"])
    def test_a_call_with_no_known_role_is_refused(self, role_call: Callable[..., HookDecision], role: str) -> None:
        """Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."""
        assert role_call(role, "Read").verdict == HookVerdict.REFUSE

    def test_the_local_mode_is_unchanged(self, role_call: Callable[..., HookDecision]) -> None:
        """Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."""
        assert role_call(None, "Write", mode=HookMode.LOCAL).verdict == HookVerdict.ALLOW

    @pytest.mark.xfail(strict=True, reason="The engine lacks a mapping of each agent to its role.")
    def test_an_agent_acts_as_its_own_role(self, role_call: Callable[..., HookDecision]) -> None:
        """Proves the parity rows of ``TKT-31`` and ``.claude/hooks/guard_role.py``."""
        assert role_call("backend-engineer", "Write", agent="planner").verdict == HookVerdict.REFUSE

    def test_the_hook_of_the_ci_refuses_the_call_of_an_ai_tool(
        self, ci_project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Proves the parity row of ``.claude/hooks/guard_role.py``."""
        monkeypatch.setenv(GuardRoleHook.ROLE_SETTING, "architect")
        event = {"hook_event_name": "PreToolUse", "cwd": str(ci_project), "tool_name": "Write", "tool_input": {}}
        flow = HookFlow(source=io.StringIO(json.dumps(event)), out=io.StringIO(), err=io.StringIO())

        code = flow.answer(HookName.GUARD_ROLE.value, False, "claude-code", HookMode.CI)

        assert code == ExitCode.USAGE
