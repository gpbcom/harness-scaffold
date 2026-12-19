from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.pack.off.exception import (
    SEInvalidRuleOffException,
    SERuleOffInvalidReason,
    SERuleOffInvalidRule,
)
from hscaffold.model.module.rule.pack.off.off import RuleOff


class TestRuleOff:
    def test_defaults(self) -> None:
        off = RuleOff(rule="PY-3", reason="Not used here.")

        assert off.rule == "PY-3"
        assert off.reason == "Not used here."

    def test_full_valid_construction(self) -> None:
        off = RuleOff(rule="  one-class-per-file ", reason="  The legacy code mixes them.  ")

        assert off.rule == "one-class-per-file"
        assert off.reason == "The legacy code mixes them."

    def test_none_becomes_the_default(self) -> None:
        for field in ("rule", "reason"):
            data: Dict[str, JsonValue] = {"rule": "PY-3", "reason": "Why."}
            expected = SERuleOffInvalidRule if field == "rule" else SERuleOffInvalidReason
            data[field] = None

            with pytest.raises(expected):
                RuleOff.model_validate(data)

    def test_a_missing_required_field_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            RuleOff.model_validate({"rule": "PY-3"})
        with pytest.raises(ValidationError):
            RuleOff.model_validate({"reason": "Why."})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("rule", "py_3", SERuleOffInvalidRule),
            ("rule", "PY-0", SERuleOffInvalidRule),
            ("rule", "PY-03", SERuleOffInvalidRule),
            ("rule", "One-Class", SERuleOffInvalidRule),
            ("rule", "", SERuleOffInvalidRule),
            ("rule", "   ", SERuleOffInvalidRule),
            ("rule", 5, SERuleOffInvalidRule),
            ("rule", True, SERuleOffInvalidRule),
            ("reason", "", SERuleOffInvalidReason),
            ("reason", "   ", SERuleOffInvalidReason),
            ("reason", " \n ", SERuleOffInvalidReason),
            ("reason", 5, SERuleOffInvalidReason),
            ("reason", ["a"], SERuleOffInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"rule": "PY-3", "reason": "Why."}
        data[field] = value

        with pytest.raises(exception):
            RuleOff.model_validate(data)

    @pytest.mark.parametrize("rule", ["PY-3", "TKT-12", "one-class-per-file", "enum"])
    def test_a_rule_id_and_a_language_rule_name_are_accepted(self, rule: str) -> None:
        assert RuleOff(rule=rule, reason="Why.").rule == rule

    @pytest.mark.parametrize("exception", [SERuleOffInvalidReason, SERuleOffInvalidRule])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleOffException)
        assert issubclass(SEInvalidRuleOffException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RuleOff.model_validate({"rule": "PY-3", "reason": "Why.", "colour": "red"})

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        off = RuleOff(rule="PY-3", reason="Why.")

        with pytest.raises(ValidationError):
            off.reason = "Other."

    def test_round_trip(self) -> None:
        off = RuleOff(rule="PY-3", reason="Why.")

        assert RuleOff.model_validate(off.model_dump()) == off
        assert RuleOff.model_validate_json(off.model_dump_json()) == off
