from __future__ import annotations

# Standard library imports
from enum import Enum
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus, ContradictionValueKind


class TestEnums:
    def test_the_statuses_have_their_values(self) -> None:
        assert ContradictionStatus.CLEARED.value == "cleared"
        assert ContradictionStatus.CONFIRMED.value == "confirmed"
        assert ContradictionStatus.POSSIBLE.value == "possible"

    def test_the_value_kinds_have_their_values(self) -> None:
        assert ContradictionValueKind.ENUM.value == "enum"
        assert ContradictionValueKind.LIMIT.value == "limit"
        assert ContradictionValueKind.MODAL.value == "modal"
        assert ContradictionValueKind.NUMBER.value == "number"

    def test_each_enum_has_exactly_its_pinned_members(self) -> None:
        assert {status.value for status in ContradictionStatus} == {"cleared", "confirmed", "possible"}
        assert {kind.value for kind in ContradictionValueKind} == {"enum", "limit", "modal", "number"}

    @pytest.mark.parametrize("enum", [ContradictionStatus, ContradictionValueKind])
    def test_every_value_is_kebab_case(self, enum: Type[Enum]) -> None:
        assert all("_" not in member.value and member.value == member.value.lower() for member in enum)

    @pytest.mark.parametrize("enum", [ContradictionStatus, ContradictionValueKind])
    def test_the_values_are_unique(self, enum: Type[Enum]) -> None:
        values = [member.value for member in enum]
        assert len(values) == len(set(values))

    def test_a_member_is_built_from_its_value(self) -> None:
        assert ContradictionStatus("cleared") is ContradictionStatus.CLEARED
        assert ContradictionValueKind("modal") is ContradictionValueKind.MODAL

    def test_a_member_equals_its_value_string(self) -> None:
        assert ContradictionStatus.POSSIBLE == "possible"

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="maybe"):
            ContradictionStatus("maybe")
        with pytest.raises(ValueError, match="date"):
            ContradictionValueKind("date")
