from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.language_packs.rules.exceptions import (
    SEInvalidPackRuleException,
    SEPackRuleInvalidEnforcers,
    SEPackRuleInvalidName,
    SEPackRuleInvalidStatement,
)
from hscaffold.models.language_packs.rules.rule import PackRule

VALID = {"name": "no-classmethod", "statement": "No classmethod in src.", "enforcers": ["pytest tests/conventions"]}


class TestPackRule:
    @pytest.mark.parametrize("field", ["name", "statement", "enforcers"])
    def test_defaults(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            PackRule.model_validate(values)

    def test_full_valid_construction(self) -> None:
        rule = PackRule(name="one-class-per-file", statement="One class per file.", enforcers=["a", "b"])
        assert rule.name == "one-class-per-file"
        assert rule.statement == "One class per file."
        assert rule.enforcers == ["a", "b"]
        assert PackRule.NAME_PATTERN == r"^[a-z0-9]+(-[a-z0-9]+)*$"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SEPackRuleInvalidName),
            ("statement", SEPackRuleInvalidStatement),
            ("enforcers", SEPackRuleInvalidEnforcers),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            PackRule.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEPackRuleInvalidName),
            ("name", "No_Rule", SEPackRuleInvalidName),
            ("name", "a--b", SEPackRuleInvalidName),
            ("name", "-a", SEPackRuleInvalidName),
            ("name", "a-", SEPackRuleInvalidName),
            ("name", "A", SEPackRuleInvalidName),
            ("name", 3, SEPackRuleInvalidName),
            ("name", True, SEPackRuleInvalidName),
            ("statement", "", SEPackRuleInvalidStatement),
            ("statement", "  ", SEPackRuleInvalidStatement),
            ("statement", 3, SEPackRuleInvalidStatement),
            ("statement", True, SEPackRuleInvalidStatement),
            ("enforcers", [], SEPackRuleInvalidEnforcers),
            ("enforcers", "pytest", SEPackRuleInvalidEnforcers),
            ("enforcers", [""], SEPackRuleInvalidEnforcers),
            ("enforcers", ["  "], SEPackRuleInvalidEnforcers),
            ("enforcers", [3], SEPackRuleInvalidEnforcers),
            ("enforcers", ["a", "a"], SEPackRuleInvalidEnforcers),
            ("enforcers", [" a", "a "], SEPackRuleInvalidEnforcers),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            PackRule.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidPackRuleException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidPackRuleException, ValidationError)):
            PackRule.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        rule = PackRule.model_validate(VALID)
        assert PackRule.model_validate(rule.model_dump()) == rule
        assert PackRule.model_validate_json(rule.model_dump_json()) == rule

    def test_the_statement_is_stripped(self) -> None:
        assert PackRule.model_validate({**VALID, "statement": " Keep it. "}).statement == "Keep it."

    def test_the_model_is_frozen(self) -> None:
        rule = PackRule.model_validate(VALID)
        with pytest.raises(ValidationError):
            rule.name = "other"
