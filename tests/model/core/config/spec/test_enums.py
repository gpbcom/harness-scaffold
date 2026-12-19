from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.core.config.spec.enums import SpecChangeFormat


class TestEnums:
    def test_spec_change_format_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in SpecChangeFormat] == [
            ("DELTA", "delta"),
            ("IN_PLACE", "in-place"),
        ]

    def test_spec_change_format_is_a_str_enum(self) -> None:
        assert issubclass(SpecChangeFormat, StrEnum)

    def test_spec_change_format_values_are_unique_and_hold_no_underscore(self) -> None:
        values = [member.value for member in SpecChangeFormat]

        assert len(values) == len(set(values))
        assert all("_" not in value for value in values)
