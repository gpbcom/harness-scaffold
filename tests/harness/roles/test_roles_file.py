from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Set

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.roles.helpers import ROLE_NAMES, role, roles
from tests.harness.wiring.helpers import read_json


class TestRolesFile:
    KEYS: ClassVar[Set[str]] = {
        "name",
        "purpose",
        "agents",
        "tools",
        "writes",
        "max_turns",
        "time_limit_min",
        "budget",
        "state",
    }
    READ_ONLY_BASH: ClassVar[List[str]] = [
        "git diff",
        "git log",
        "git show",
        "python3 .claude/scripts/tickets/ticket_tree.py diff",
        "python3 .claude/scripts/verification/verification.py verdict",
        "python3 .claude/scripts/verification/verification.py show",
    ]
    EDIT_TOOLS: ClassVar[Set[str]] = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
    WRITERS: ClassVar[Dict[str, bool]] = {
        "Architect": False,
        "Backend Engineer": True,
        "Frontend Engineer": True,
        "Test Engineer": True,
        "Code Reviewer": False,
        "Release Engineer": True,
    }

    def test_the_file_has_an_about_text_and_a_roles_list(self) -> None:
        document = read_json(".claude/roles.json")
        assert set(document) == {"about", "roles"}
        assert isinstance(document["about"], str)
        assert document["about"].strip()

    def test_the_six_roles_come_in_the_expected_order(self) -> None:
        assert tuple(record["name"] for record in roles()) == ROLE_NAMES

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_a_role_has_exactly_the_expected_keys(self, name: str) -> None:
        expected = self.KEYS | ({"bash"} if name == "Code Reviewer" else set())
        assert set(role(name)) == expected

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_a_purpose_has_one_to_three_hundred_characters(self, name: str) -> None:
        purpose = role(name)["purpose"]
        assert isinstance(purpose, str)
        assert 1 <= len(purpose) <= 300

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_max_turns_is_an_integer_of_sixty_within_its_bounds(self, name: str) -> None:
        value = role(name)["max_turns"]
        assert type(value) is int
        assert 1 <= value <= 200
        assert value == 60

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_the_time_limit_is_an_integer_of_ninety_minutes_within_its_bounds(self, name: str) -> None:
        value = role(name)["time_limit_min"]
        assert type(value) is int
        assert 1 <= value <= 240
        assert value == 90

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_the_budget_is_two_euros(self, name: str) -> None:
        assert role(name)["budget"] == {"amount": 2, "currency": "EUR"}

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_every_role_is_active(self, name: str) -> None:
        assert role(name)["state"] == "Active"

    @pytest.mark.parametrize("name", ROLE_NAMES)
    def test_only_the_roles_that_change_files_write(self, name: str) -> None:
        assert role(name)["writes"] is self.WRITERS[name]

    def test_the_code_reviewer_has_no_tool_that_edits_a_file(self) -> None:
        tools = role("Code Reviewer")["tools"]
        assert isinstance(tools, list)
        assert not self.EDIT_TOOLS & set(tools)

    def test_the_code_reviewer_runs_only_its_read_only_commands_and_its_verdict(self) -> None:
        bash: JsonValue = role("Code Reviewer")["bash"]
        assert bash == self.READ_ONLY_BASH

    @pytest.mark.parametrize("name", [name for name in ROLE_NAMES if name != "Code Reviewer"])
    def test_no_other_role_has_a_bash_list(self, name: str) -> None:
        assert "bash" not in role(name)
