from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.module.setup.interview.objective.enums import ObjectiveBand


class TestEnums:
    def test_objective_band_has_its_members_in_the_order_they_are_asked(self) -> None:
        assert [(member.name, member.value) for member in ObjectiveBand] == [
            ("PASSABLE", "passable"),
            ("GOOD", "good"),
            ("EXCELLENT", "excellent"),
        ]

    def test_objective_band_is_a_string_enum(self) -> None:
        assert issubclass(ObjectiveBand, StrEnum)

    def test_objective_band_values_are_unique(self) -> None:
        values = [member.value for member in ObjectiveBand]
        assert len(values) == len(set(values))

    def test_objective_band_values_are_kebab_case(self) -> None:
        for member in ObjectiveBand:
            assert "_" not in member.value
