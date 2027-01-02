from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.instruction.gap.enums import InstructionGapReason

PINNED: List[str] = [
    "binary",
    "encoding",
    "missing-include",
    "outside-project",
    "too-large",
    "unclaimed",
    "unparsable",
    "unreadable",
]


class TestEnums:
    def test_the_instruction_gap_reason_has_its_pinned_values_in_order(self) -> None:
        assert [member.value for member in InstructionGapReason] == PINNED

    def test_the_instruction_gap_reason_has_its_pinned_names(self) -> None:
        assert [member.name for member in InstructionGapReason] == [value.upper().replace("-", "_") for value in PINNED]

    @pytest.mark.parametrize("value", PINNED)
    def test_a_member_is_built_from_its_value(self, value: str) -> None:
        assert InstructionGapReason(value) == value
