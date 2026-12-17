from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigUnknownKey,
    SEInvalidHarnessConfigException,
)
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.core.config.rule.hook.exception import (
    SEInvalidRuleHooksConfigException,
    SERuleHooksConfigInvalidCheck,
    SERuleHooksConfigInvalidFixRounds,
    SERuleHooksConfigInvalidFormat,
)


class TestRuleHooksConfig:
    FULL_YAML = """
format: false
check: false
max-fix-rounds: 5
"""

    def test_defaults(self) -> None:
        config = RuleHooksConfig.model_validate({})

        assert config.format is True
        assert config.check is True
        assert config.fix_rounds == 2
        assert RuleHooksConfig.SECTION == "rules.hooks"
        assert RuleHooksConfig.FIX_ROUNDS_MIN == 0
        assert RuleHooksConfig.FIX_ROUNDS_MAX == 10

    def test_full_valid_construction(self) -> None:
        config = RuleHooksConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.format is False
        assert config.check is False
        assert config.fix_rounds == 5

    @pytest.mark.parametrize("key", ["format", "check", "max-fix-rounds"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert RuleHooksConfig.model_validate({key: None}) == RuleHooksConfig()

    @pytest.mark.parametrize("value", [0, 1, 10])
    def test_the_bounds_of_the_fix_rounds_are_accepted(self, value: int) -> None:
        assert RuleHooksConfig.model_validate({"max-fix-rounds": value}).fix_rounds == value

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("format", "true", SERuleHooksConfigInvalidFormat),
            ("format", "yes", SERuleHooksConfigInvalidFormat),
            ("format", 1, SERuleHooksConfigInvalidFormat),
            ("format", [True], SERuleHooksConfigInvalidFormat),
            ("check", "true", SERuleHooksConfigInvalidCheck),
            ("check", 0, SERuleHooksConfigInvalidCheck),
            ("check", {"a": 1}, SERuleHooksConfigInvalidCheck),
            ("max-fix-rounds", -1, SERuleHooksConfigInvalidFixRounds),
            ("max-fix-rounds", 11, SERuleHooksConfigInvalidFixRounds),
            ("max-fix-rounds", True, SERuleHooksConfigInvalidFixRounds),
            ("max-fix-rounds", False, SERuleHooksConfigInvalidFixRounds),
            ("max-fix-rounds", "2", SERuleHooksConfigInvalidFixRounds),
            ("max-fix-rounds", 2.5, SERuleHooksConfigInvalidFixRounds),
            ("max-fix-rounds", [2], SERuleHooksConfigInvalidFixRounds),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error_type: Type[SEInvalidRuleHooksConfigException]
    ) -> None:
        with pytest.raises(error_type):
            RuleHooksConfig.model_validate({key: value})

    def test_a_refused_value_is_an_invalid_harness_config_exception(self) -> None:
        assert issubclass(SEInvalidRuleHooksConfigException, SEInvalidHarnessConfigException)

        with pytest.raises(SEInvalidRuleHooksConfigException):
            RuleHooksConfig.model_validate({"max-fix-rounds": 11})

    @pytest.mark.parametrize("key", ["max_fix_rounds", "colour", "formatter"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            RuleHooksConfig.model_validate({key: True})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = RuleHooksConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"format", "check", "max-fix-rounds"}
        assert RuleHooksConfig.model_validate(dumped) == config
        assert RuleHooksConfig.model_validate(config) == config
