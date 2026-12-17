from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.enums import AgentRole


class TestEnums:
    def test_the_roles_have_their_values(self) -> None:
        assert AgentRole.CODE.value == "code"
        assert AgentRole.OTHER.value == "other"
        assert AgentRole.TESTS.value == "tests"

    def test_the_enum_has_exactly_its_pinned_members(self) -> None:
        assert [role.value for role in AgentRole] == ["code", "other", "tests"]

    def test_every_value_is_kebab_case(self) -> None:
        values: List[str] = [role.value for role in AgentRole]

        assert all("_" not in value and value == value.lower() for value in values)

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values: List[str] = [role.value for role in AgentRole]

        assert len(set(values)) == len(values)
        assert len(AgentRole.__members__) == len(list(AgentRole))

    def test_a_member_is_built_from_its_value(self) -> None:
        assert AgentRole("tests") is AgentRole.TESTS

    def test_a_member_equals_its_value_string(self) -> None:
        assert AgentRole.CODE == "code"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="docs"):
            AgentRole("docs")
