from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.model.module.setup.interview.question.option.exception import (
    SEInvalidQuestionOptionException,
    SEQuestionOptionInvalidDescription,
    SEQuestionOptionInvalidId,
    SEQuestionOptionInvalidLabel,
    SEQuestionOptionInvalidProposedFrom,
    SEQuestionOptionInvalidRecommended,
)
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption

Values = Dict[str, Union[str, int, bool, None]]


class TestQuestionOption:
    @pytest.fixture
    def values(self) -> Values:
        return {"id": "pytest", "label": "pytest"}

    def test_defaults(self, values: Values) -> None:
        option = QuestionOption.model_validate(values)
        assert option.description is None
        assert option.recommended is False
        assert option.proposed_from is None
        assert option.is_proposed is False
        assert QuestionOption.FREE_ID == "free"

    def test_full_valid_construction(self, values: Values) -> None:
        values.update({"description": "The usual runner.", "recommended": True, "proposed-from": "pyproject.toml"})
        option = QuestionOption.model_validate(values)
        assert option.id == "pytest"
        assert option.label == "pytest"
        assert option.description == "The usual runner."
        assert option.recommended is True
        assert option.proposed_from == "pyproject.toml"
        assert option.is_proposed is True

    @pytest.mark.parametrize("field", ["description", "recommended", "proposed_from"])
    def test_none_becomes_the_default(self, values: Values, field: str) -> None:
        defaults = QuestionOption.model_validate(values)
        values[field] = None
        option = QuestionOption.model_validate(values)
        assert getattr(option, field) == getattr(defaults, field)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "a b", SEQuestionOptionInvalidId),
            ("id", "free", SEQuestionOptionInvalidId),
            ("id", "", SEQuestionOptionInvalidId),
            ("id", "   ", SEQuestionOptionInvalidId),
            ("id", None, SEQuestionOptionInvalidId),
            ("id", 3, SEQuestionOptionInvalidId),
            ("label", "", SEQuestionOptionInvalidLabel),
            ("label", "   ", SEQuestionOptionInvalidLabel),
            ("label", None, SEQuestionOptionInvalidLabel),
            ("label", 3, SEQuestionOptionInvalidLabel),
            ("description", "", SEQuestionOptionInvalidDescription),
            ("description", 3, SEQuestionOptionInvalidDescription),
            ("recommended", "yes", SEQuestionOptionInvalidRecommended),
            ("recommended", 1, SEQuestionOptionInvalidRecommended),
            ("proposed_from", "", SEQuestionOptionInvalidProposedFrom),
            ("proposed_from", 3, SEQuestionOptionInvalidProposedFrom),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, None],
        exception: Type[SEInvalidQuestionOptionException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            QuestionOption.model_validate(values)

    def test_the_reserved_free_id_is_refused_whatever_its_padding(self, values: Values) -> None:
        values["id"] = " free "
        with pytest.raises(SEQuestionOptionInvalidId):
            QuestionOption.model_validate(values)

    def test_the_id_and_the_label_are_stripped(self, values: Values) -> None:
        values.update({"id": " uv ", "label": "  uv  "})
        option = QuestionOption.model_validate(values)
        assert (option.id, option.label) == ("uv", "uv")

    def test_the_id_error_names_the_field_and_the_value(self, values: Values) -> None:
        values["id"] = "a b"
        with pytest.raises(SEQuestionOptionInvalidId) as caught:
            QuestionOption.model_validate(values)
        assert caught.value.cause == "Invalid id: 'a b'."

    def test_every_field_exception_is_a_question_option_exception(self) -> None:
        for exception in (
            SEQuestionOptionInvalidDescription,
            SEQuestionOptionInvalidId,
            SEQuestionOptionInvalidLabel,
            SEQuestionOptionInvalidProposedFrom,
            SEQuestionOptionInvalidRecommended,
        ):
            assert issubclass(exception, SEInvalidQuestionOptionException)

    def test_an_option_is_frozen(self, values: Values) -> None:
        option = QuestionOption.model_validate(values)
        with pytest.raises(ValidationError):
            option.label = "other"

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            QuestionOption.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        values.update({"description": "The usual runner.", "recommended": True, "proposed-from": "pyproject.toml"})
        option = QuestionOption.model_validate(values)
        dumped = option.model_dump(mode="json")
        assert "proposed-from" in dumped
        assert QuestionOption.model_validate(dumped) == option
