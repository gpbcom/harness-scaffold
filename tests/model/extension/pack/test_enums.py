from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.pack.enums import CodeItemKind, CostClass


class TestEnums:
    def test_the_code_item_kinds_have_their_values(self) -> None:
        assert CodeItemKind.CLASS.value == "class"
        assert CodeItemKind.FUNCTION.value == "function"
        assert CodeItemKind.GAP.value == "gap"
        assert CodeItemKind.ROUTE.value == "route"
        assert CodeItemKind.EVENT.value == "event"
        assert CodeItemKind.JOB.value == "job"
        assert CodeItemKind.SCREEN.value == "screen"
        assert CodeItemKind.STATE.value == "state"

    def test_the_cost_classes_have_their_values(self) -> None:
        assert CostClass.HEAVY.value == "heavy"
        assert CostClass.LIGHT.value == "light"

    def test_each_enum_has_exactly_its_pinned_members(self) -> None:
        assert [kind.name for kind in CodeItemKind] == [
            "CLASS",
            "EVENT",
            "FUNCTION",
            "GAP",
            "JOB",
            "ROUTE",
            "SCREEN",
            "STATE",
        ]
        assert [cost.name for cost in CostClass] == ["HEAVY", "LIGHT"]

    @pytest.mark.parametrize("enum_class", [CodeItemKind, CostClass])
    def test_every_value_is_kebab_case(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert all("_" not in value and value == value.lower() for value in values)

    @pytest.mark.parametrize("enum_class", [CodeItemKind, CostClass])
    def test_every_value_is_a_string(self, enum_class: Type[Enum]) -> None:
        assert all(isinstance(member, str) for member in enum_class)
