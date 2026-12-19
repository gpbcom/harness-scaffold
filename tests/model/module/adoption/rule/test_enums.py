from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus

PINNED: Dict[Type[StrEnum], List[str]] = {
    ExtractedRuleOrigin: [
        "branch-protection",
        "ci",
        "codeowners",
        "hook",
        "inferred",
        "instruction",
        "linter",
    ],
    ExtractedRuleStatus: ["confirmed", "edited", "extracted", "proposed", "rejected"],
}


class TestEnums:
    @pytest.mark.parametrize("kind", list(PINNED))
    def test_each_enum_has_its_pinned_values_in_order(self, kind: Type[StrEnum]) -> None:
        assert [member.value for member in kind] == PINNED[kind]

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_a_member_is_built_from_its_value(self, kind: Type[StrEnum]) -> None:
        for value in PINNED[kind]:
            assert kind(value) == value

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_an_unknown_value_is_refused(self, kind: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="no-such-value"):
            kind("no-such-value")

    def test_the_branch_protection_origin_is_kebab_case(self) -> None:
        assert ExtractedRuleOrigin.BRANCH_PROTECTION.value == "branch-protection"
