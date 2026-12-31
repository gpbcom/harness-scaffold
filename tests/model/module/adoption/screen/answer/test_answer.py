from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.screen.answer.answer import DrawingAnswer
from hscaffold.model.module.adoption.screen.answer.exception import (
    SEDrawingAnswerInvalidPage,
    SEInvalidDrawingAnswerException,
)

PAGE = "# Sign-in screen\n\n| Field | Type |"


def valid_data() -> Dict[str, JsonValue]:
    return {"page": PAGE}


class TestDrawingAnswer:
    def test_defaults(self) -> None:
        assert DrawingAnswer.model_fields["page"].is_required()

        with pytest.raises(ValidationError):
            DrawingAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = DrawingAnswer(page=PAGE)

        assert answer.page == PAGE

    def test_a_page_with_surrounding_spaces_is_stripped(self) -> None:
        answer = DrawingAnswer.model_validate({"page": f"  \n{PAGE}\n  "})

        assert answer.page == PAGE

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEDrawingAnswerInvalidPage):
            DrawingAnswer.model_validate({"page": None})

    @pytest.mark.parametrize("value", [True, 5, "", "   \n\t "])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEDrawingAnswerInvalidPage):
            DrawingAnswer.model_validate({"page": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DrawingAnswer.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        answer = DrawingAnswer.model_validate(valid_data())

        assert DrawingAnswer.model_validate(answer.model_dump()) == answer
        assert DrawingAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = DrawingAnswer.model_validate(valid_data())

        with pytest.raises(ValidationError):
            answer.page = "another page"

    @pytest.mark.parametrize(
        ("exception", "base"),
        [
            (SEDrawingAnswerInvalidPage, SEInvalidDrawingAnswerException),
            (SEInvalidDrawingAnswerException, SEInvalidModelException),
        ],
    )
    def test_the_exceptions_derive_from_the_model_base(self, exception: Type[Exception], base: Type[Exception]) -> None:
        assert issubclass(exception, base)
