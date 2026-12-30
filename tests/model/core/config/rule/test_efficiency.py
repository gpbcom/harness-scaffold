from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.rule.config import RulesConfig


class TestRulesConfigEfficiency:
    def test_a_section_without_efficiency_requires_the_report(self) -> None:
        config = RulesConfig.model_validate({})

        assert config.efficiency is None
        assert config.requires_efficiency_report is True

    @pytest.mark.parametrize(
        ("section", "expected"),
        [
            ({}, True),
            ({"required-before-next-phase": True}, True),
            ({"required-before-next-phase": False}, False),
        ],
    )
    def test_the_efficiency_section_decides_whether_the_report_is_required(
        self, section: Dict[str, JsonValue], expected: bool
    ) -> None:
        config = RulesConfig.model_validate({"efficiency": section})

        assert config.requires_efficiency_report is expected

    def test_the_dump_leaves_out_an_unset_efficiency_section(self) -> None:
        config = RulesConfig.model_validate({})

        assert config.efficiency is None
        assert "efficiency" not in config.model_dump()

    def test_the_dump_keeps_a_set_efficiency_section(self) -> None:
        config = RulesConfig.model_validate({"efficiency": {"required-before-next-phase": False}})

        dumped = config.model_dump()

        assert dumped["efficiency"] == {"required-before-next-phase": False}
        assert RulesConfig.model_validate(dumped) == config

    def test_an_unknown_key_under_efficiency_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey, match=r"rules\.efficiency\.required-after-phase"):
            RulesConfig.model_validate({"efficiency": {"required-after-phase": True}})
