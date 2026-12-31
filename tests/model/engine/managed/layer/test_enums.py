from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.engine.managed.layer.enums import LayerOperation, OverlapChoice


class TestEnums:
    def test_the_layer_operations_have_their_values(self) -> None:
        values: Dict[str, str] = {member.name: member.value for member in LayerOperation}
        assert values == {
            "ADD": "add",
            "APPEND": "append",
            "CHANGE": "change",
            "OFF": "off",
            "REMOVE": "remove",
            "REPLACE": "replace",
        }

    def test_the_overlap_choices_have_their_kebab_case_values(self) -> None:
        values: Dict[str, str] = {member.name: member.value for member in OverlapChoice}
        assert values == {"KEEP_EXTENSION": "keep-extension", "TAKE_BASE": "take-base"}

    @pytest.mark.parametrize("enum", [LayerOperation, OverlapChoice])
    def test_the_members_are_sorted_by_name(self, enum: Type[StrEnum]) -> None:
        names = [member.name for member in enum]
        assert names == sorted(names)

    @pytest.mark.parametrize("enum", [LayerOperation, OverlapChoice])
    def test_each_is_a_string_enum(self, enum: Type[StrEnum]) -> None:
        assert issubclass(enum, StrEnum)
