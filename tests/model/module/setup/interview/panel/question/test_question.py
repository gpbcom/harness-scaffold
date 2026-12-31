from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.panel.question.exception import (
    SEInvalidPanelQuestionException,
    SEPanelQuestionInvalidOptions,
    SEPanelQuestionInvalidQuestion,
    SEPanelQuestionInvalidReason,
)
from hscaffold.model.module.setup.interview.panel.question.question import PanelQuestion
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption


def an_option(option_id: str, recommended: bool = False) -> Dict[str, JsonValue]:
    return {"id": option_id, "label": option_id.upper(), "recommended": recommended}


def a_question() -> Dict[str, JsonValue]:
    return {
        "question": "Which Git host?",
        "reason": "The scan found no remote.",
        "options": [an_option("a", True), an_option("b")],
    }


class TestPanelQuestion:
    @pytest.mark.parametrize("field", ["question", "reason", "options"])
    def test_defaults(self, field: str) -> None:
        data = a_question()
        del data[field]

        assert PanelQuestion.model_fields[field].is_required()
        with pytest.raises(ValidationError):
            PanelQuestion.model_validate(data)

    def test_full_valid_construction(self) -> None:
        question = PanelQuestion.model_validate(
            {
                "question": " Which Git host? ",
                "reason": " The scan found no remote. ",
                "options": [an_option("a", True), QuestionOption.model_validate(an_option("b"))],
            }
        )

        assert question.question == "Which Git host?"
        assert question.reason == "The scan found no remote."
        assert [option.id for option in question.options] == ["a", "b"]
        assert all(isinstance(option, QuestionOption) for option in question.options)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("question", SEPanelQuestionInvalidQuestion),
            ("reason", SEPanelQuestionInvalidReason),
            ("options", SEPanelQuestionInvalidOptions),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = a_question()
        data[field] = None

        with pytest.raises(exception):
            PanelQuestion.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("question", "", SEPanelQuestionInvalidQuestion),
            ("question", "   ", SEPanelQuestionInvalidQuestion),
            ("question", 5, SEPanelQuestionInvalidQuestion),
            ("question", True, SEPanelQuestionInvalidQuestion),
            ("reason", "", SEPanelQuestionInvalidReason),
            ("reason", "  ", SEPanelQuestionInvalidReason),
            ("reason", 5, SEPanelQuestionInvalidReason),
            ("reason", ["why"], SEPanelQuestionInvalidReason),
            ("options", "a", SEPanelQuestionInvalidOptions),
            ("options", 5, SEPanelQuestionInvalidOptions),
            ("options", {"id": "a", "label": "A"}, SEPanelQuestionInvalidOptions),
            ("options", [{"id": "two words", "label": "A"}], SEInvalidModelException),
            ("options", [{"id": "a", "label": ""}], SEInvalidModelException),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_question()
        data[field] = value

        with pytest.raises(exception):
            PanelQuestion.model_validate(data)

    @pytest.mark.parametrize("key", ["role", "technique", "topic-id", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        data = a_question()
        data[key] = "analyst"

        with pytest.raises(ValidationError):
            PanelQuestion.model_validate(data)

    @pytest.mark.parametrize("count", [0, 1, 5])
    def test_the_number_of_options_is_left_to_the_proposal(self, count: int) -> None:
        data = a_question()
        data["options"] = [an_option(f"o{index}") for index in range(count)]

        assert len(PanelQuestion.model_validate(data).options) == count

    def test_the_order_of_the_recommended_option_is_left_to_the_proposal(self) -> None:
        data = a_question()
        data["options"] = [an_option("a"), an_option("b", True)]

        question = PanelQuestion.model_validate(data)

        assert [option.recommended for option in question.options] == [False, True]

    @pytest.mark.parametrize(
        "exception",
        [SEPanelQuestionInvalidOptions, SEPanelQuestionInvalidQuestion, SEPanelQuestionInvalidReason],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPanelQuestionException)
        assert issubclass(SEInvalidPanelQuestionException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        question = PanelQuestion.model_validate(a_question())

        with pytest.raises(ValidationError):
            question.reason = "other"

    def test_round_trip(self) -> None:
        question = PanelQuestion.model_validate(a_question())

        dumped = question.model_dump(mode="json")

        assert isinstance(dumped["options"], List)
        assert PanelQuestion.model_validate(dumped) == question
