from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from tests.harness.guard_role.helpers import bash, denied
from tests.harness.wiring.helpers import agent_body, agent_frontmatter, agent_path, repo_root


class TestVerificationRoles:
    @pytest.mark.parametrize("command", ["verification.py run", "verification.py guard", "verification.py blocked"])
    def test_the_verifier_is_the_test_engineer_and_names_its_commands(self, command: str) -> None:
        assert command in agent_body(agent_path("verifier"))

    @pytest.mark.parametrize("agent", ["verifier", "reviewer"])
    @pytest.mark.parametrize("tool", ["Write", "Edit"])
    def test_a_role_that_does_not_write_has_no_write_tool(self, agent: str, tool: str) -> None:
        tools = [item.strip() for item in agent_frontmatter(agent_path(agent)).get("tools", "").split(",")]
        assert tool not in tools

    @pytest.mark.parametrize("text", ["verification.py verdict", "PASS", "CHANGES_REQUESTED"])
    def test_the_reviewer_is_the_code_reviewer_and_names_its_verdicts(self, text: str) -> None:
        assert text in agent_body(agent_path("reviewer"))

    @pytest.mark.parametrize(
        "command",
        [
            "verification.py open",
            "verification.py sync",
            "repair.py open",
            "repair.py start",
            "repair.py handoff",
        ],
    )
    def test_the_integrator_is_the_release_engineer_and_names_its_commands(self, command: str) -> None:
        assert command in agent_body(agent_path("integrator"))

    @pytest.mark.parametrize("text", ["repair.py assign", "contract change"])
    def test_the_planner_is_the_architect_and_names_its_commands(self, text: str) -> None:
        assert text in agent_body(agent_path("planner"))

    @pytest.mark.parametrize("script", ["verification/verification.py", "repair/repair.py"])
    def test_the_scripts_the_roles_name_exist(self, script: str) -> None:
        assert (repo_root() / ".claude" / "scripts" / script).is_file()

    @pytest.mark.parametrize(
        "command",
        [
            "python3 .claude/scripts/verification/verification.py show --ticket T9.01",
            "python3 .claude/scripts/verification/verification.py verdict --ticket T9.01 --commit abc "
            '--verdict CHANGES_REQUESTED --findings-json \'[{"file": "a.py", "line": 1}]\'',
        ],
    )
    def test_the_code_reviewer_may_run_the_verification_commands(self, command: str) -> None:
        assert not denied(bash(command, role="Code Reviewer"))

    def test_the_code_reviewer_may_not_redirect_a_verdict_into_a_file(self) -> None:
        command = "python3 .claude/scripts/verification/verification.py show --ticket T9.01 > findings.json"
        assert denied(bash(command, role="Code Reviewer"))
