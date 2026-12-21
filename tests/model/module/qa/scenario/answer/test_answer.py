from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.scenario.ambiguity.ambiguity import ScenarioAmbiguity
from hscaffold.model.module.qa.scenario.answer.answer import ScenarioAnswer
from hscaffold.model.module.qa.scenario.answer.exception import (
    SEInvalidScenarioAnswerException,
    SEScenarioAnswerDuplicateRule,
    SEScenarioAnswerEmpty,
    SEScenarioAnswerInvalidAmbiguity,
    SEScenarioAnswerInvalidRules,
)
from hscaffold.model.module.qa.scenario.answer.rule.rule import ScenarioRuleAnswer


def a_positive() -> Dict[str, JsonValue]:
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


def a_rule(name: str = "R-A1-07") -> Dict[str, JsonValue]:
    return {"rule": name, "forbids": False, "positive": a_positive()}


def an_ambiguity_data() -> Dict[str, JsonValue]:
    return {
        "question": "Is a closed order refused for every user?",
        "spec-refs": ["UC-A1-04"],
        "options": ["Refused for every user", "Refused but for a manager"],
    }


def an_answer(**changes: JsonValue) -> ScenarioAnswer:
    data: Dict[str, JsonValue] = {"rules": [a_rule()]}
    data.update(changes)
    return ScenarioAnswer.model_validate(data)


class TestScenarioAnswer:
    def test_defaults(self) -> None:
        answer = ScenarioAnswer.model_validate({"rules": [a_rule()]})
        assert answer.ambiguity is None

    def test_full_valid_construction(self) -> None:
        answer = ScenarioAnswer(
            rules=[
                ScenarioRuleAnswer.model_validate(a_rule("R-A1-07")),
                ScenarioRuleAnswer.model_validate(a_rule("R-A1-08")),
            ],
            ambiguity=ScenarioAmbiguity.model_validate(an_ambiguity_data()),
        )
        assert [item.rule for item in answer.rules] == ["R-A1-07", "R-A1-08"]
        assert answer.ambiguity == ScenarioAmbiguity.model_validate(an_ambiguity_data())

    def test_none_becomes_the_default(self) -> None:
        answer = ScenarioAnswer.model_validate({"rules": None, "ambiguity": an_ambiguity_data()})
        assert answer.rules == []
        assert an_answer(ambiguity=None).ambiguity is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("rules", "R-A1-07", SEScenarioAnswerInvalidRules),
            ("rules", {"rule": "R-A1-07"}, SEScenarioAnswerInvalidRules),
            ("rules", [3], SEScenarioAnswerInvalidRules),
            ("rules", ["R-A1-07"], SEScenarioAnswerInvalidRules),
            ("ambiguity", "unclear", SEScenarioAnswerInvalidAmbiguity),
            ("ambiguity", 3, SEScenarioAnswerInvalidAmbiguity),
            ("ambiguity", {"question": ""}, SEScenarioAnswerInvalidAmbiguity),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_answer(**{field: bad})

    def test_an_answer_with_no_rule_and_no_ambiguity_is_refused(self) -> None:
        with pytest.raises(SEScenarioAnswerEmpty):
            ScenarioAnswer.model_validate({})

    def test_an_answer_with_an_empty_rule_list_and_no_ambiguity_is_refused(self) -> None:
        with pytest.raises(SEScenarioAnswerEmpty):
            an_answer(rules=[])

    def test_two_rules_with_the_same_name_are_refused(self) -> None:
        with pytest.raises(SEScenarioAnswerDuplicateRule):
            an_answer(rules=[a_rule("R-A1-07"), a_rule("R-A1-07")])

    def test_an_answer_with_an_ambiguity_and_no_rule_is_valid(self) -> None:
        answer = ScenarioAnswer.model_validate({"ambiguity": an_ambiguity_data()})
        assert answer.rules == []
        assert answer.ambiguity is not None

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_answer(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_answer().ambiguity = None

    @pytest.mark.parametrize(
        "exception",
        [
            SEScenarioAnswerDuplicateRule,
            SEScenarioAnswerEmpty,
            SEScenarioAnswerInvalidAmbiguity,
            SEScenarioAnswerInvalidRules,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidScenarioAnswerException)
        assert issubclass(SEInvalidScenarioAnswerException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        answer = an_answer(ambiguity=an_ambiguity_data())
        dumped = answer.model_dump(by_alias=True)
        assert ScenarioAnswer.model_validate(dumped) == answer
        assert ScenarioAnswer.model_validate_json(answer.model_dump_json(by_alias=True)) == answer
