from __future__ import annotations

# Standard library imports
from typing import Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.guard_role.helpers import ROLE_NAMES, bash, denied, guard_role

FILE_INPUT: Dict[str, JsonValue] = {"file_path": "x.py", "content": "x"}
MCP_TOOL = "mcp__github__merge_pull_request"
BACKEND_COMMANDS = [
    "git status",
    "uv run pytest tests/harness -n 2",
    "gh pr create --draft --title x --body y",
    "gh pr edit 12 --remove-label bug",
]


class TestGuardRoleTools:
    @pytest.mark.parametrize("role", [*ROLE_NAMES, None])
    def test_local_mode_lets_a_write_through(self, role: Optional[str]) -> None:
        assert guard_role("Write", FILE_INPUT, role=role, ci=False) == {}

    @pytest.mark.parametrize("role", [*ROLE_NAMES, None])
    def test_local_mode_lets_a_commit_through(self, role: Optional[str]) -> None:
        assert bash("git commit -m x", role=role, ci=False) == {}

    @pytest.mark.parametrize("role", [None, "Deployer"])
    def test_without_a_known_role_every_call_is_denied(self, role: Optional[str]) -> None:
        assert denied(guard_role("Read", {"file_path": "x.py"}, role=role))

    def test_the_architect_cannot_run_a_command(self) -> None:
        assert denied(bash("git status", role="Architect"))

    def test_the_architect_cannot_write(self) -> None:
        decision = guard_role("Write", FILE_INPUT, role="Architect")
        assert denied(decision)
        assert "Architect" in str(decision["permissionDecisionReason"])
        assert "E-F25-20" in str(decision["permissionDecisionReason"])

    def test_the_architect_can_read(self) -> None:
        assert guard_role("Read", {"file_path": "x.py"}, role="Architect") == {}

    @pytest.mark.parametrize(("role", "agent_type"), [("Release Engineer", None), (None, "integrator")])
    def test_the_release_engineer_cannot_create_a_file(self, role: Optional[str], agent_type: Optional[str]) -> None:
        decision = guard_role("Write", FILE_INPUT, role=role, agent_type=agent_type)
        assert denied(decision)
        assert "Release Engineer" in str(decision["permissionDecisionReason"])
        assert "E-F25-20" in str(decision["permissionDecisionReason"])

    @pytest.mark.parametrize(("role", "agent_type"), [("Release Engineer", None), (None, "integrator")])
    def test_the_release_engineer_can_edit_a_file(self, role: Optional[str], agent_type: Optional[str]) -> None:
        assert guard_role("Edit", FILE_INPUT, role=role, agent_type=agent_type) == {}

    @pytest.mark.parametrize(("role", "agent_type"), [("Backend Engineer", None), (None, "implementer")])
    @pytest.mark.parametrize("tool", ["Write", "Edit"])
    def test_the_backend_engineer_can_change_files(
        self, tool: str, role: Optional[str], agent_type: Optional[str]
    ) -> None:
        assert guard_role(tool, FILE_INPUT, role=role, agent_type=agent_type) == {}

    @pytest.mark.parametrize(("role", "agent_type"), [("Backend Engineer", None), (None, "implementer")])
    @pytest.mark.parametrize("command", BACKEND_COMMANDS)
    def test_the_backend_engineer_can_run_its_commands(
        self, command: str, role: Optional[str], agent_type: Optional[str]
    ) -> None:
        assert bash(command, role=role, agent_type=agent_type) == {}

    def test_the_verifier_can_run_a_command(self) -> None:
        assert bash("git status", role="Test Engineer", agent_type="verifier") == {}

    @pytest.mark.parametrize("role", ROLE_NAMES)
    def test_no_role_can_merge_a_pull_request_through_mcp(self, role: str) -> None:
        assert denied(guard_role(MCP_TOOL, {"pullNumber": 1}, role=role))
