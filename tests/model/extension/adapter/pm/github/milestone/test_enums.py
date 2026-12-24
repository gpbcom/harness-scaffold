from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import List

# First-party imports
from hscaffold.model.extension.adapter.pm.github.milestone.enums import MilestoneState


class TestEnums:
    def test_milestone_state_holds_exactly_the_pinned_members_and_values(self) -> None:
        members = [(member.name, member.value) for member in MilestoneState]
        assert members == [("CLOSED", "closed"), ("OPEN", "open")]

    def test_milestone_state_is_a_string_enum(self) -> None:
        assert issubclass(MilestoneState, StrEnum)

    def test_milestone_state_holds_no_duplicate_value(self) -> None:
        values: List[str] = [member.value for member in MilestoneState]
        assert len(set(values)) == len(values)

    def test_no_value_of_milestone_state_holds_an_underscore(self) -> None:
        assert all("_" not in member.value for member in MilestoneState)
