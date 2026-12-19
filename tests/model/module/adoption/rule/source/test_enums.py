from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind

PINNED: List[str] = [
    "ai-instruction",
    "branch-protection",
    "ci",
    "codeowners",
    "hook",
    "inferred",
    "linter-config",
]


class TestEnums:
    def test_the_rule_source_kind_has_its_pinned_values_in_order(self) -> None:
        assert [member.value for member in RuleSourceKind] == PINNED

    @pytest.mark.parametrize("value", PINNED)
    def test_a_member_is_built_from_its_value(self, value: str) -> None:
        assert RuleSourceKind(value) == value

    def test_an_unknown_value_is_refused(self) -> None:
        with pytest.raises(ValueError, match="no-such-value"):
            RuleSourceKind("no-such-value")

    def test_the_values_are_kebab_case(self) -> None:
        assert all("_" not in member.value for member in RuleSourceKind)
        assert RuleSourceKind.AI_INSTRUCTION.value == "ai-instruction"
        assert RuleSourceKind.LINTER_CONFIG.value == "linter-config"
