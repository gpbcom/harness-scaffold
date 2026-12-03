from __future__ import annotations

# Standard library imports
from typing import Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.guard_role.helpers import bash, denied, guard_role

WHO = [("Code Reviewer", None), (None, "reviewer")]
FILE_INPUT: Dict[str, JsonValue] = {"file_path": "x.py", "content": "x"}
REFUSED_COMMANDS = [
    "git commit -m x",
    "git add .",
    "git push",
    "echo x > file.txt",
    "git diff > out.patch",
    "git diff --output=out.patch",
    "tee notes.txt",
    "rm -rf build",
    "touch x",
    "git diff $(touch x)",
    'git log "$(rm -rf build)"',
    "git show `touch x`",
    "git diff <(touch x)",
    "sed -i s/a/b/ f.py",
    'env -S "rm -rf build" git diff',
    "env --split-string='touch x' git diff",
    "git log | xargs git diff",
    "env git diff",
    "python3 .claude/scripts/tickets/ticket_tree.py handoff --task K01",
]
ALLOWED_COMMANDS = [
    "git diff",
    "git log --oneline -5",
    "git show HEAD",
    "python3 .claude/scripts/tickets/ticket_tree.py diff --ticket T1.05 --name-only",
]


class TestGuardRoleReviewer:
    @pytest.mark.parametrize(("role", "agent_type"), WHO)
    @pytest.mark.parametrize("tool", ["Write", "Edit", "MultiEdit", "NotebookEdit"])
    def test_the_code_reviewer_cannot_change_a_file(
        self, tool: str, role: Optional[str], agent_type: Optional[str]
    ) -> None:
        decision = guard_role(tool, FILE_INPUT, role=role, agent_type=agent_type)
        assert denied(decision)
        assert "Code Reviewer" in str(decision["permissionDecisionReason"])

    @pytest.mark.parametrize(("role", "agent_type"), WHO)
    @pytest.mark.parametrize("command", REFUSED_COMMANDS)
    def test_the_code_reviewer_cannot_run_a_command_that_writes(
        self, command: str, role: Optional[str], agent_type: Optional[str]
    ) -> None:
        decision = bash(command, role=role, agent_type=agent_type)
        assert denied(decision)
        assert "Code Reviewer" in str(decision["permissionDecisionReason"])

    @pytest.mark.parametrize(("role", "agent_type"), WHO)
    @pytest.mark.parametrize("command", ALLOWED_COMMANDS)
    def test_the_code_reviewer_can_read_the_diff(
        self, command: str, role: Optional[str], agent_type: Optional[str]
    ) -> None:
        assert bash(command, role=role, agent_type=agent_type) == {}

    @pytest.mark.parametrize(("role", "agent_type"), WHO)
    @pytest.mark.parametrize("tool", ["Read", "Grep", "Glob"])
    def test_the_code_reviewer_can_read_files(self, tool: str, role: Optional[str], agent_type: Optional[str]) -> None:
        assert guard_role(tool, {"pattern": "x"}, role=role, agent_type=agent_type) == {}

    @pytest.mark.parametrize("command", ["git commit -m x", "echo x > file.txt"])
    def test_the_reviewer_agent_keeps_its_limits_under_another_role(self, command: str) -> None:
        decision = bash(command, role="Backend Engineer", agent_type="reviewer")
        assert denied(decision)
        assert "Code Reviewer" in str(decision["permissionDecisionReason"])

    def test_the_reviewer_agent_cannot_write_under_another_role(self) -> None:
        decision = guard_role("Write", FILE_INPUT, role="Backend Engineer", agent_type="reviewer")
        assert denied(decision)
        assert "Code Reviewer" in str(decision["permissionDecisionReason"])
