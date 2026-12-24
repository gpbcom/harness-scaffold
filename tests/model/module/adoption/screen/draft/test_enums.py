from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.screen.draft.enums import DraftCause, DraftOutcome


class TestEnums:
    @pytest.mark.parametrize(
        ("enumeration", "expected"),
        [
            (
                DraftCause,
                {
                    "MISSING_SOURCE": "missing-source",
                    "NO_MARK": "no-mark",
                    "NO_SOURCE": "no-source",
                    "SECTION": "section",
                    "UNKNOWN_STATE": "unknown-state",
                },
            ),
            (
                DraftOutcome,
                {
                    "PROPOSAL": "proposal",
                    "REFUSED": "refused",
                    "SKELETON": "skeleton",
                    "UNCHANGED": "unchanged",
                    "UNOWNED": "unowned",
                    "WRITTEN": "written",
                },
            ),
        ],
    )
    def test_the_members_and_values_are_those_of_the_interface(
        self, enumeration: Type[StrEnum], expected: Dict[str, str]
    ) -> None:
        assert {member.name: member.value for member in enumeration} == expected

    @pytest.mark.parametrize("enumeration", [DraftCause, DraftOutcome])
    def test_the_values_are_unique(self, enumeration: Type[StrEnum]) -> None:
        assert len({member.value for member in enumeration}) == len(list(enumeration.__members__))
