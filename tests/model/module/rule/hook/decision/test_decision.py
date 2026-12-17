from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.decision.exception import (
    SEHookDecisionInvalidMessages,
    SEHookDecisionInvalidVerdict,
)
from hscaffold.model.module.rule.hook.enums import HookVerdict


class TestHookDecision:
    def test_defaults(self) -> None:
        decision = HookDecision()

        assert decision.verdict == HookVerdict.ALLOW
        assert decision.messages == []

    def test_full_valid_construction(self) -> None:
        decision = HookDecision.model_validate({"verdict": "refuse", "messages": ["ruff failed", "fix it"]})

        assert decision.verdict == HookVerdict.REFUSE
        assert decision.messages == ["ruff failed", "fix it"]

    def test_a_verdict_member_is_accepted(self) -> None:
        assert HookDecision(verdict=HookVerdict.REPORT).verdict == HookVerdict.REPORT

    @pytest.mark.parametrize("key", ["verdict", "messages"])
    def test_none_becomes_the_default(self, key: str) -> None:
        assert HookDecision.model_validate({key: None}) == HookDecision()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("verdict", "block", SEHookDecisionInvalidVerdict),
            ("verdict", "", SEHookDecisionInvalidVerdict),
            ("verdict", 5, SEHookDecisionInvalidVerdict),
            ("verdict", True, SEHookDecisionInvalidVerdict),
            ("messages", "one line", SEHookDecisionInvalidMessages),
            ("messages", [5], SEHookDecisionInvalidMessages),
            ("messages", [None], SEHookDecisionInvalidMessages),
            ("messages", 5, SEHookDecisionInvalidMessages),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {}
        data[field] = value

        with pytest.raises(exception):
            HookDecision.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            HookDecision.model_validate({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        decision = HookDecision()

        with pytest.raises(ValidationError):
            decision.verdict = HookVerdict.REFUSE

    def test_round_trip(self) -> None:
        decision = HookDecision(verdict=HookVerdict.REPORT, messages=["a", "b"])

        assert HookDecision.model_validate(decision.model_dump(by_alias=True)) == decision
        assert HookDecision.model_validate_json(decision.model_dump_json()) == decision
