from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Set

# Third-party imports
import pytest

# First-party imports
from tests.harness.roles.helpers import ROLE_AGENTS, ROLE_NAMES, agent_tools, role, roles
from tests.harness.wiring.helpers import agent_path, repo_root


class TestRolesAgents:
    TOOLS: ClassVar[Dict[str, Set[str]]] = {
        "Architect": {"Read", "Grep", "Glob"},
        "Backend Engineer": {"Read", "Grep", "Glob", "Edit", "Write", "Bash"},
        "Frontend Engineer": {"Read", "Grep", "Glob", "Edit", "Write", "Bash"},
        "Test Engineer": {"Read", "Grep", "Glob", "Edit", "Write", "Bash"},
        "Code Reviewer": {"Read", "Grep", "Glob", "Bash"},
        "Release Engineer": {"Read", "Grep", "Glob", "Edit", "Bash"},
    }

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_a_role_maps_to_its_expected_agents(self, name: str) -> None:
        assert tuple(role(name)["agents"]) == ROLE_AGENTS[name]

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_every_agent_of_a_role_is_a_file_of_the_agents_folder(self, name: str) -> None:
        for agent in ROLE_AGENTS[name]:
            assert agent_path(agent).is_file()

    def test_no_agent_is_in_two_roles(self) -> None:
        named = [agent for record in roles() for agent in record["agents"]]
        assert len(named) == len(set(named))

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_a_role_lists_the_expected_tools(self, name: str) -> None:
        tools = role(name)["tools"]
        assert isinstance(tools, list)
        assert set(tools) == self.TOOLS[name]

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_a_role_never_widens_the_tools_of_its_agents(self, name: str) -> None:
        union: Set[str] = set()
        for agent in role(name)["agents"]:
            union |= agent_tools(agent)
        assert set(role(name)["tools"]) == union

    @pytest.mark.parametrize("folder", [".claude/ci/agents", ".github/agents"])
    def test_no_second_set_of_agents_exists(self, folder: str) -> None:
        assert not (repo_root() / folder).exists()

    def test_every_agent_the_roles_name_is_a_file_of_the_agents_folder(self) -> None:
        for record in roles():
            for agent in record["agents"]:
                assert agent_path(agent).parent == repo_root() / ".claude" / "agents"
                assert agent_path(agent).is_file()
