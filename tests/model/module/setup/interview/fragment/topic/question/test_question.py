from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.fragment.topic.question.exception import (
    SEInvalidQuestionOptionsException,
    SEQuestionOptionsInvalidOptions,
    SEQuestionOptionsInvalidQuestionId,
)
from hscaffold.model.module.setup.interview.fragment.topic.question.question import QuestionOptions
from hscaffold.model.module.setup.interview.topic.option.option import TopicOption


class TestQuestionOptions:
    def test_defaults(self) -> None:
        entry = QuestionOptions(question_id="TT-28.1")

        assert entry.options == []

    def test_full_valid_construction(self) -> None:
        entry = QuestionOptions.model_validate(
            {"question-id": " TT-28.1 ", "options": [TopicOption(label="FastAPI"), {"label": "Django"}]}
        )

        assert entry.question_id == "TT-28.1"
        assert [option.label for option in entry.options] == ["FastAPI", "Django"]

    def test_none_becomes_the_default(self) -> None:
        entry = QuestionOptions.model_validate({"question_id": "TT-28.1", "options": None})

        assert entry.options == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("question_id", "", SEQuestionOptionsInvalidQuestionId),
            ("question_id", "   ", SEQuestionOptionsInvalidQuestionId),
            ("question_id", 5, SEQuestionOptionsInvalidQuestionId),
            ("question_id", None, SEQuestionOptionsInvalidQuestionId),
            ("options", "FastAPI", SEQuestionOptionsInvalidOptions),
            ("options", 5, SEQuestionOptionsInvalidOptions),
            ("options", {"label": "FastAPI"}, SEQuestionOptionsInvalidOptions),
            ("options", ["FastAPI"], SEQuestionOptionsInvalidOptions),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"question_id": "TT-28.1"}
        data[field] = value

        with pytest.raises(exception):
            QuestionOptions.model_validate(data)

    def test_a_missing_question_id_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            QuestionOptions.model_validate({"options": []})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            QuestionOptions.model_validate({"question_id": "TT-28.1", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        entry = QuestionOptions(question_id="TT-28.1")

        with pytest.raises(ValidationError):
            entry.question_id = "TT-28.2"

    def test_round_trip(self) -> None:
        entry = QuestionOptions(question_id="TT-28.1", options=[TopicOption(label="FastAPI")])

        assert QuestionOptions.model_validate(entry.model_dump()) == entry
        assert QuestionOptions.model_validate_json(entry.model_dump_json(by_alias=True)) == entry

    @pytest.mark.parametrize("exception", [SEQuestionOptionsInvalidOptions, SEQuestionOptionsInvalidQuestionId])
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidQuestionOptionsException)
        assert issubclass(SEInvalidQuestionOptionsException, SEInvalidModelException)
