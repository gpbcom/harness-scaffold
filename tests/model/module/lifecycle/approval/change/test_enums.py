from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.module.lifecycle.approval.change.enums import ChangeCaller


class TestEnums:
    def test_change_caller_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in ChangeCaller] == [("PACK", "pack"), ("RULE", "rule")]

    def test_change_caller_is_a_string_enum(self) -> None:
        assert issubclass(ChangeCaller, StrEnum)

    def test_change_caller_values_are_unique(self) -> None:
        values = [member.value for member in ChangeCaller]
        assert len(values) == len(set(values))

    def test_change_caller_values_are_kebab_case(self) -> None:
        for member in ChangeCaller:
            assert "_" not in member.value
            assert member.value == member.value.lower()
