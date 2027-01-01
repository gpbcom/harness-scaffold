from __future__ import annotations

# Standard library imports
from enum import StrEnum

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel


class TestEnums:
    def test_override_level_has_its_three_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in OverrideLevel] == [
            ("COMPANY", "company"),
            ("ENGINE", "engine"),
            ("PROJECT", "project"),
        ]

    def test_override_level_is_a_string_enum(self) -> None:
        assert issubclass(OverrideLevel, StrEnum)

    @pytest.mark.parametrize(
        ("value", "member"),
        [("company", OverrideLevel.COMPANY), ("engine", OverrideLevel.ENGINE), ("project", OverrideLevel.PROJECT)],
    )
    def test_each_value_is_accepted(self, value: str, member: OverrideLevel) -> None:
        assert OverrideLevel(value) is member
