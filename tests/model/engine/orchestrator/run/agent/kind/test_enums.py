from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.orchestrator.run.agent.kind.enums import AgentToolSet


class TestEnums:
    def test_the_tool_sets_have_their_values_in_order(self) -> None:
        assert [tool_set.value for tool_set in AgentToolSet] == ["none", "read-only", "editing"]

    def test_every_value_is_kebab_case(self) -> None:
        values: List[str] = [member.value for member in AgentToolSet]

        assert all("_" not in value and value == value.lower() for value in values)

    def test_every_value_maps_to_exactly_one_member(self) -> None:
        values: List[str] = [member.value for member in AgentToolSet]

        assert len(set(values)) == len(values)
        assert len(AgentToolSet.__members__) == len(list(AgentToolSet))

    @pytest.mark.parametrize(
        ("value", "member"),
        [("none", "NONE"), ("read-only", "READ_ONLY"), ("editing", "EDITING")],
    )
    def test_a_member_is_built_from_its_value(self, value: str, member: str) -> None:
        assert AgentToolSet(value) is AgentToolSet[member]

    def test_a_member_equals_its_value_string(self) -> None:
        assert AgentToolSet.NONE == "none"
        assert AgentToolSet.READ_ONLY == "read-only"
        assert AgentToolSet.EDITING == "editing"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="write-only"):
            AgentToolSet("write-only")
