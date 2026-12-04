from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.models.agent_runs.enums import AgentTier, AgentTool


class TestEnums:
    def test_the_tiers_have_their_values(self) -> None:
        assert AgentTier.STRONG.value == "strong"
        assert AgentTier.MID.value == "mid"
        assert AgentTier.LIGHT.value == "light"

    def test_the_tools_have_their_values(self) -> None:
        assert AgentTool.READ.value == "read"
        assert AgentTool.SEARCH.value == "search"
        assert AgentTool.EDIT.value == "edit"
        assert AgentTool.WRITE.value == "write"
        assert AgentTool.SHELL.value == "shell"

    def test_each_enum_has_exactly_its_pinned_members(self) -> None:
        assert [tier.value for tier in AgentTier] == ["strong", "mid", "light"]
        assert [tool.value for tool in AgentTool] == ["read", "search", "edit", "write", "shell"]

    @pytest.mark.parametrize("enum_class", [AgentTier, AgentTool])
    def test_every_value_is_kebab_case(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert all("_" not in value and value == value.lower() for value in values)

    @pytest.mark.parametrize("enum_class", [AgentTier, AgentTool])
    def test_every_value_maps_to_exactly_one_member(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert len(set(values)) == len(values)
        assert len(enum_class.__members__) == len(list(enum_class))

    def test_a_member_is_built_from_its_value(self) -> None:
        assert AgentTier("mid") is AgentTier.MID
        assert AgentTool("shell") is AgentTool.SHELL

    def test_a_member_equals_its_value_string(self) -> None:
        assert AgentTier.STRONG == "strong"
        assert AgentTool.EDIT == "edit"

    @pytest.mark.parametrize(("enum_class", "value"), [(AgentTier, "huge"), (AgentTool, "browse")])
    def test_an_unknown_value_is_refused(self, enum_class: Type[Enum], value: str) -> None:
        with pytest.raises(ValueError, match=value):
            enum_class(value)
