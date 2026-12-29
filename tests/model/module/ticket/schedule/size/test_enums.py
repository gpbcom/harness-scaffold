from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.schedule.size.enums import CalibrationRule


class TestEnums:
    def test_the_calibration_rules_have_their_values(self) -> None:
        expected: Dict[str, str] = {"MEDIAN": "median", "RATIO": "ratio"}

        assert {rule.name: rule.value for rule in CalibrationRule} == expected

    def test_a_calibration_rule_is_built_from_its_value(self) -> None:
        assert CalibrationRule("ratio") is CalibrationRule.RATIO

    def test_an_unknown_calibration_rule_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid CalibrationRule"):
            CalibrationRule("mean")
