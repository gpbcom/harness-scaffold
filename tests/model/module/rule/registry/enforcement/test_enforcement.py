from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.enforcement.exception import (
    SEInvalidRuleEnforcementException,
    SERuleEnforcementInvalidEnforcers,
    SERuleEnforcementInvalidRuleId,
)


def a_test() -> Enforcer:
    return Enforcer(kind=EnforcerKind.TEST, path="tests/a.py", what="checks it")


class TestRuleEnforcement:
    def test_defaults(self) -> None:
        assert RuleEnforcement(rule_id="RULE-1").enforcers == []
        with pytest.raises(ValidationError):
            RuleEnforcement.model_validate({"enforcers": []})

    def test_full_valid_construction(self) -> None:
        entry = RuleEnforcement.model_validate(
            {"rule_id": "TKT-22", "enforcers": [a_test(), {"kind": "hook", "path": "hooks/a.py", "what": "guards"}]}
        )

        assert entry.rule_id == "TKT-22"
        assert entry.enforcers == [a_test(), Enforcer(kind=EnforcerKind.HOOK, path="hooks/a.py", what="guards")]

    def test_none_becomes_the_default(self) -> None:
        assert RuleEnforcement.model_validate({"rule_id": "RULE-1", "enforcers": None}).enforcers == []
        with pytest.raises(SERuleEnforcementInvalidRuleId):
            RuleEnforcement.model_validate({"rule_id": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("rule_id", "", SERuleEnforcementInvalidRuleId),
            ("rule_id", 5, SERuleEnforcementInvalidRuleId),
            ("rule_id", True, SERuleEnforcementInvalidRuleId),
            ("enforcers", "a", SERuleEnforcementInvalidEnforcers),
            ("enforcers", 5, SERuleEnforcementInvalidEnforcers),
            ("enforcers", True, SERuleEnforcementInvalidEnforcers),
            ("enforcers", {}, SERuleEnforcementInvalidEnforcers),
            ("enforcers", [5], SERuleEnforcementInvalidEnforcers),
            ("enforcers", ["a"], SERuleEnforcementInvalidEnforcers),
            ("enforcers", [{"kind": "nope", "path": "a.py", "what": "x"}], SERuleEnforcementInvalidEnforcers),
            ("enforcers", [{"kind": "test", "path": "/abs.py", "what": "x"}], SERuleEnforcementInvalidEnforcers),
            (
                "enforcers",
                [{"kind": "test", "path": "a.py", "what": "x", "extra": 1}],
                SERuleEnforcementInvalidEnforcers,
            ),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"rule_id": "RULE-1"}
        data[field] = value

        with pytest.raises(exception):
            RuleEnforcement.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RuleEnforcement.model_validate({"rule_id": "RULE-1", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            RuleEnforcement(rule_id="RULE-1").rule_id = "RULE-2"

    @pytest.mark.parametrize("exception", [SERuleEnforcementInvalidEnforcers, SERuleEnforcementInvalidRuleId])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleEnforcementException)
        assert issubclass(SEInvalidRuleEnforcementException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        entry = RuleEnforcement(rule_id="RULE-1", enforcers=[a_test()])

        assert entry.model_dump() == {"rule_id": "RULE-1", "enforcers": [a_test().model_dump()]}
        assert RuleEnforcement.model_validate(entry.model_dump()) == entry
        assert RuleEnforcement.model_validate_json(entry.model_dump_json()) == entry
