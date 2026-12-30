from __future__ import annotations

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.rule.efficiency.config import RuleEfficiencyConfig
from hscaffold.model.core.config.rule.efficiency.exception import (
    SEInvalidRuleEfficiencyConfigException,
    SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase,
)


class TestRuleEfficiencyConfig:
    def test_defaults(self) -> None:
        config = RuleEfficiencyConfig.model_validate({})

        assert config.required_before_next_phase is True
        assert RuleEfficiencyConfig.SECTION == "rules.efficiency"

    def test_full_valid_construction(self) -> None:
        config = RuleEfficiencyConfig.model_validate(yaml.safe_load("required-before-next-phase: false\n"))

        assert config.required_before_next_phase is False

    def test_none_becomes_the_default(self) -> None:
        config = RuleEfficiencyConfig.model_validate({"required-before-next-phase": None})

        assert config.required_before_next_phase is True

    @pytest.mark.parametrize("value", ["yes", 1, []])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase):
            RuleEfficiencyConfig.model_validate({"required-before-next-phase": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            RuleEfficiencyConfig.model_validate({"required-after-phase": True})

    def test_round_trip(self) -> None:
        config = RuleEfficiencyConfig.model_validate({"required-before-next-phase": False})

        dumped = config.model_dump()

        assert dumped == {"required-before-next-phase": False}
        assert RuleEfficiencyConfig.model_validate(dumped) == config

    def test_a_refused_value_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidRuleEfficiencyConfigException, SEInvalidModelException)
        assert issubclass(SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase, SEInvalidRuleEfficiencyConfigException)
