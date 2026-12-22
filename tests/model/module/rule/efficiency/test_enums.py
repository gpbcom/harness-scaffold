from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.efficiency.enums import EfficiencySection, LeverPriority


class TestEnums:
    @pytest.mark.parametrize(
        ("enum", "expected"),
        [
            (
                EfficiencySection,
                {
                    "AT_A_GLANCE": "at-a-glance",
                    "TIME": "time",
                    "TOKENS": "tokens",
                    "REWORK": "rework",
                    "GAPS": "gaps",
                    "PERSON_LOAD": "person-load",
                    "LEVERS": "levers",
                    "SOURCES": "sources",
                },
            ),
            (
                LeverPriority,
                {
                    "BEFORE_NEXT_PHASE": "before-next-phase",
                    "DURING_PHASE": "during-phase",
                    "WHEN_CONVENIENT": "when-convenient",
                },
            ),
        ],
    )
    def test_each_enum_has_its_exact_members_and_values(self, enum: Type[StrEnum], expected: Dict[str, str]) -> None:
        assert {member.name: member.value for member in enum} == expected

    def test_the_sections_are_declared_in_report_order(self) -> None:
        order: List[str] = [section.value for section in EfficiencySection]

        assert order == [
            "at-a-glance",
            "time",
            "tokens",
            "rework",
            "gaps",
            "person-load",
            "levers",
            "sources",
        ]

    def test_a_section_is_built_from_its_value(self) -> None:
        assert EfficiencySection("person-load") is EfficiencySection.PERSON_LOAD

    def test_a_lever_priority_is_built_from_its_value(self) -> None:
        assert LeverPriority("before-next-phase") is LeverPriority.BEFORE_NEXT_PHASE

    @pytest.mark.parametrize("value", ["person_load", "", "At-A-Glance"])
    def test_an_unknown_section_is_refused(self, value: str) -> None:
        with pytest.raises(ValueError, match="not a valid EfficiencySection"):
            EfficiencySection(value)

    @pytest.mark.parametrize("value", ["before_next_phase", "", "later"])
    def test_an_unknown_lever_priority_is_refused(self, value: str) -> None:
        with pytest.raises(ValueError, match="not a valid LeverPriority"):
            LeverPriority(value)
