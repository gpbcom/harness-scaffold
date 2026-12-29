from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict

# First-party imports
from hscaffold.model.engine.brief.violation.enums import BriefViolationKind


class TestEnums:
    def test_the_five_kinds_have_their_kebab_case_values(self) -> None:
        values: Dict[str, str] = {member.name: member.value for member in BriefViolationKind}
        assert values == {
            "MISSING_FIELD": "missing-field",
            "NO_INSTRUCTION": "no-instruction",
            "NO_TEMPLATE": "no-template",
            "OUTSIDE_BLOCK": "outside-block",
            "UNCLOSED_BLOCK": "unclosed-block",
        }

    def test_the_kinds_are_sorted_by_name(self) -> None:
        names = [member.name for member in BriefViolationKind]
        assert names == sorted(names)

    def test_the_kind_is_a_string_enum(self) -> None:
        assert issubclass(BriefViolationKind, StrEnum)
