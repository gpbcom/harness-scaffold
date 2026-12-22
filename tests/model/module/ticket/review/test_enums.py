from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.review.enums import FindingSeverity, ReviewDecision, ReviewMode


class TestEnums:
    def test_the_finding_severities_have_their_values(self) -> None:
        assert FindingSeverity.BLOCKING.value == "blocking"
        assert FindingSeverity.FOLLOW_UP.value == "follow-up"

    def test_the_review_decisions_have_their_values(self) -> None:
        assert ReviewDecision.APPROVE.value == "approve"
        assert ReviewDecision.CHANGES.value == "changes"

    def test_the_review_modes_have_their_values(self) -> None:
        assert ReviewMode.CONFIRM.value == "confirm"
        assert ReviewMode.FULL.value == "full"

    def test_each_enum_has_exactly_its_pinned_members(self) -> None:
        assert [member.name for member in FindingSeverity] == ["BLOCKING", "FOLLOW_UP"]
        assert [member.name for member in ReviewDecision] == ["APPROVE", "CHANGES"]
        assert [member.name for member in ReviewMode] == ["CONFIRM", "FULL"]

    @pytest.mark.parametrize("enum_class", [FindingSeverity, ReviewDecision, ReviewMode])
    def test_every_value_is_a_kebab_case_string(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert all(isinstance(member, str) for member in enum_class)
        assert all("_" not in value and value == value.lower() for value in values)

    @pytest.mark.parametrize("enum_class", [FindingSeverity, ReviewDecision, ReviewMode])
    def test_every_enum_is_unique(self, enum_class: Type[Enum]) -> None:
        values: List[str] = [member.value for member in enum_class]

        assert len(values) == len(set(values))
        assert len(enum_class.__members__) == len(values)
