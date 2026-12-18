from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.rule.budget.config import RuleBudgetConfig
from hscaffold.model.core.config.rule.budget.exception import (
    SEInvalidRuleBudgetConfigException,
    SERuleBudgetConfigInvalidIndexBytes,
    SERuleBudgetConfigInvalidReason,
    SERuleBudgetConfigInvalidSessionBytes,
)
from hscaffold.model.core.config.rule.exception import SEInvalidRulesConfigException


class TestRuleBudgetConfig:
    FULL_YAML = """
session-bytes: 60000
index-bytes: 15000
reason: The index grew with the new rules.
"""

    def test_defaults(self) -> None:
        config = RuleBudgetConfig.model_validate({})

        assert config.session_bytes == 48500
        assert config.index_bytes == 12000
        assert config.reason is None
        assert RuleBudgetConfig.SECTION == "rules.budget"

    def test_full_valid_construction(self) -> None:
        config = RuleBudgetConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        assert config.session_bytes == 60000
        assert config.index_bytes == 15000
        assert config.reason == "The index grew with the new rules."

    @pytest.mark.parametrize("key", ["session-bytes", "index-bytes", "reason"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert RuleBudgetConfig.model_validate({key: None}) == RuleBudgetConfig()

    def test_the_bounds_and_defaults_are_class_constants(self) -> None:
        assert RuleBudgetConfig.SESSION_BYTES_MIN == 1
        assert RuleBudgetConfig.INDEX_BYTES_MIN == 1
        assert RuleBudgetConfig.SESSION_BYTES_DEFAULT == 48500
        assert RuleBudgetConfig.INDEX_BYTES_DEFAULT == 12000

    @pytest.mark.parametrize("key", ["session-bytes", "index-bytes"])
    def test_the_lower_bound_of_a_limit_is_accepted(self, key: str) -> None:
        config = RuleBudgetConfig.model_validate({key: 1})

        assert getattr(config, key.replace("-", "_")) == 1

    @pytest.mark.parametrize(
        ("key", "value", "error_type"),
        [
            ("session-bytes", 0, SERuleBudgetConfigInvalidSessionBytes),
            ("session-bytes", -1, SERuleBudgetConfigInvalidSessionBytes),
            ("session-bytes", True, SERuleBudgetConfigInvalidSessionBytes),
            ("session-bytes", "5", SERuleBudgetConfigInvalidSessionBytes),
            ("session-bytes", 2.5, SERuleBudgetConfigInvalidSessionBytes),
            ("session-bytes", [5], SERuleBudgetConfigInvalidSessionBytes),
            ("index-bytes", 0, SERuleBudgetConfigInvalidIndexBytes),
            ("index-bytes", -1, SERuleBudgetConfigInvalidIndexBytes),
            ("index-bytes", True, SERuleBudgetConfigInvalidIndexBytes),
            ("index-bytes", "5", SERuleBudgetConfigInvalidIndexBytes),
            ("index-bytes", 2.5, SERuleBudgetConfigInvalidIndexBytes),
            ("index-bytes", [5], SERuleBudgetConfigInvalidIndexBytes),
            ("reason", "", SERuleBudgetConfigInvalidReason),
            ("reason", "   ", SERuleBudgetConfigInvalidReason),
            ("reason", 5, SERuleBudgetConfigInvalidReason),
            ("reason", ["why"], SERuleBudgetConfigInvalidReason),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error_type: Type[SEInvalidRuleBudgetConfigException]
    ) -> None:
        with pytest.raises(error_type):
            RuleBudgetConfig.model_validate({key: value})

    def test_the_reason_is_stripped(self) -> None:
        assert RuleBudgetConfig.model_validate({"reason": "  more rules  "}).reason == "more rules"

    def test_a_refused_value_is_an_invalid_rules_config_exception(self) -> None:
        assert issubclass(SEInvalidRuleBudgetConfigException, SEInvalidRulesConfigException)

        with pytest.raises(SEInvalidRuleBudgetConfigException):
            RuleBudgetConfig.model_validate({"index-bytes": 0})

    @pytest.mark.parametrize(
        ("key", "value", "expected"),
        [("index-bytes", 12000, True), ("index-bytes", 13000, False), ("session-bytes", 1, True)],
    )
    def test_the_index_default_is_judged_on_its_own(self, key: str, value: int, expected: bool) -> None:
        config = RuleBudgetConfig.model_validate({key: value})

        assert config.index_is_default is expected

    @pytest.mark.parametrize(
        ("key", "value", "expected"),
        [("session-bytes", 48500, True), ("session-bytes", 50000, False), ("index-bytes", 1, True)],
    )
    def test_the_session_default_is_judged_on_its_own(self, key: str, value: int, expected: bool) -> None:
        config = RuleBudgetConfig.model_validate({key: value})

        assert config.session_is_default is expected

    @pytest.mark.parametrize(
        ("data", "expected"),
        [
            ({}, False),
            ({"session-bytes": 48501}, True),
            ({"index-bytes": 12001}, True),
            ({"session-bytes": 48501, "index-bytes": 12001}, True),
            ({"session-bytes": 48500, "index-bytes": 12000}, False),
            ({"session-bytes": 40000, "index-bytes": 10000}, False),
            ({"session-bytes": 40000, "index-bytes": 12001}, True),
        ],
    )
    def test_raised_is_true_when_a_limit_is_above_its_default(self, data: Dict[str, int], expected: bool) -> None:
        assert RuleBudgetConfig.model_validate(data).raised is expected

    def test_a_raised_limit_without_a_reason_is_valid_here(self) -> None:
        config = RuleBudgetConfig.model_validate({"session-bytes": 60000})

        assert config.raised is True
        assert config.reason is None

    @pytest.mark.parametrize("key", ["session_bytes", "index_bytes", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            RuleBudgetConfig.model_validate({key: 5})

        assert key in caught.value.cause

    def test_round_trip(self) -> None:
        config = RuleBudgetConfig.model_validate(yaml.safe_load(self.FULL_YAML))

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", by_alias=True), sort_keys=False))

        assert set(dumped) == {"session-bytes", "index-bytes", "reason"}
        assert RuleBudgetConfig.model_validate(dumped) == config
        assert RuleBudgetConfig.model_validate(config) == config
