from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict


class TestEnums:
    def test_the_hook_names_have_their_values(self) -> None:
        expected: Dict[str, str] = {"CHECK_TOUCHED": "check-touched", "FORMAT_EDITED": "format-edited"}

        assert {name.name: name.value for name in HookName} == expected

    def test_the_hook_verdicts_have_their_values(self) -> None:
        expected: Dict[str, str] = {"ALLOW": "allow", "REFUSE": "refuse", "REPORT": "report"}

        assert {verdict.name: verdict.value for verdict in HookVerdict} == expected

    def test_a_hook_name_is_built_from_its_value(self) -> None:
        assert HookName("check-touched") is HookName.CHECK_TOUCHED

    @pytest.mark.parametrize("value", ["check_touched", "", "block"])
    def test_an_unknown_hook_verdict_is_refused(self, value: str) -> None:
        with pytest.raises(ValueError, match="not a valid HookVerdict"):
            HookVerdict(value)
