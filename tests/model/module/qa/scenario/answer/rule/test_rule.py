from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.scenario.answer.rule.exception import (
    SEInvalidScenarioRuleAnswerException,
    SEScenarioRuleAnswerInvalidForbids,
    SEScenarioRuleAnswerInvalidNegative,
    SEScenarioRuleAnswerInvalidPositive,
    SEScenarioRuleAnswerInvalidRule,
    SEScenarioRuleAnswerNoNegative,
)
from hscaffold.model.module.qa.scenario.answer.rule.rule import ScenarioRuleAnswer


def a_scenario_data() -> Dict[str, JsonValue]:
    return {
        "id": "SC-1.4-TECH-0042",
        "title": "A closed order refuses new lines",
        "kind": "rule",
        "persona": "field-technician",
        "release": "1.4",
        "spec-refs": ["UC-A1-04"],
        "rule-refs": ["R-A1-07"],
        "fixtures": ["company-small"],
        "surface": "gui",
        "given": ["The work order is closed"],
        "when": ["The technician adds a line to the closed work order"],
        "then": ["The new line is refused (UC-A1-04)"],
        "oracle": "state",
        "severity-if-failed": "S1",
        "status": "candidate",
    }


def a_rule_answer_data() -> Dict[str, JsonValue]:
    return {"rule": "R-A1-07", "forbids": False, "positive": a_scenario_data()}


def a_rule_answer(**changes: JsonValue) -> ScenarioRuleAnswer:
    data = a_rule_answer_data()
    data.update(changes)
    return ScenarioRuleAnswer.model_validate(data)


class TestScenarioRuleAnswer:
    def test_defaults(self) -> None:
        answer = ScenarioRuleAnswer.model_validate({"rule": "R-A1-07", "positive": a_scenario_data()})
        assert answer.forbids is False
        assert answer.negative is None

    def test_full_valid_construction(self) -> None:
        answer = ScenarioRuleAnswer(
            rule=" R-A1-07 ",
            forbids=True,
            positive=a_scenario_data(),
            negative=a_scenario_data(),
        )
        assert answer.rule == "R-A1-07"
        assert answer.forbids is True
        assert answer.positive == a_scenario_data()
        assert answer.negative == a_scenario_data()

    def test_none_becomes_the_default(self) -> None:
        answer = a_rule_answer(forbids=None, negative=None)
        assert answer.forbids is False
        assert answer.negative is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("rule", "", SEScenarioRuleAnswerInvalidRule),
            ("rule", "   ", SEScenarioRuleAnswerInvalidRule),
            ("rule", 3, SEScenarioRuleAnswerInvalidRule),
            ("rule", None, SEScenarioRuleAnswerInvalidRule),
            ("forbids", "true", SEScenarioRuleAnswerInvalidForbids),
            ("forbids", 1, SEScenarioRuleAnswerInvalidForbids),
            ("positive", {}, SEScenarioRuleAnswerInvalidPositive),
            ("positive", "scenario", SEScenarioRuleAnswerInvalidPositive),
            ("positive", None, SEScenarioRuleAnswerInvalidPositive),
            ("negative", {}, SEScenarioRuleAnswerInvalidNegative),
            ("negative", "scenario", SEScenarioRuleAnswerInvalidNegative),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_rule_answer(**{field: bad})

    def test_a_rule_that_forbids_without_a_negative_is_refused(self) -> None:
        with pytest.raises(SEScenarioRuleAnswerNoNegative):
            a_rule_answer(forbids=True)

    def test_a_rule_that_forbids_with_a_negative_is_valid(self) -> None:
        assert a_rule_answer(forbids=True, negative=a_scenario_data()).negative == a_scenario_data()

    def test_a_rule_that_does_not_forbid_needs_no_negative(self) -> None:
        assert a_rule_answer(forbids=False).negative is None

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_rule_answer(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_rule_answer().rule = "R-A1-08"

    @pytest.mark.parametrize(
        "exception",
        [
            SEScenarioRuleAnswerInvalidForbids,
            SEScenarioRuleAnswerInvalidNegative,
            SEScenarioRuleAnswerInvalidPositive,
            SEScenarioRuleAnswerInvalidRule,
            SEScenarioRuleAnswerNoNegative,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidScenarioRuleAnswerException)
        assert issubclass(SEInvalidScenarioRuleAnswerException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        answer = a_rule_answer(forbids=True, negative=a_scenario_data())
        dumped = answer.model_dump(by_alias=True)
        assert ScenarioRuleAnswer.model_validate(dumped) == answer
        assert ScenarioRuleAnswer.model_validate_json(answer.model_dump_json(by_alias=True)) == answer
