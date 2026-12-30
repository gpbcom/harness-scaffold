from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.explanation.answer.answer import ExplanationAnswer
from hscaffold.model.module.ticket.explanation.answer.exception import (
    SEExplanationAnswerInvalidExplain,
    SEExplanationAnswerInvalidImplementation,
    SEInvalidExplanationAnswerException,
)


def valid_data() -> Dict[str, JsonValue]:
    return {
        "explain": "# How the ticket works\n\nFile by file.",
        "implementation": "# Choices\n\nEach against its alternatives.",
    }


class TestExplanationAnswer:
    def test_defaults(self) -> None:
        assert ExplanationAnswer.model_fields["explain"].is_required()
        assert ExplanationAnswer.model_fields["implementation"].is_required()

    def test_full_valid_construction(self) -> None:
        answer = ExplanationAnswer.model_validate({"explain": "  # Explain\n", "implementation": "\n# Choices  "})

        assert answer.explain == "# Explain"
        assert answer.implementation == "# Choices"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("explain", SEExplanationAnswerInvalidExplain),
            ("implementation", SEExplanationAnswerInvalidImplementation),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = None

        with pytest.raises(exception):
            ExplanationAnswer.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("explain", "", SEExplanationAnswerInvalidExplain),
            ("explain", "  \n ", SEExplanationAnswerInvalidExplain),
            ("explain", 5, SEExplanationAnswerInvalidExplain),
            ("implementation", "", SEExplanationAnswerInvalidImplementation),
            ("implementation", "  \n ", SEExplanationAnswerInvalidImplementation),
            ("implementation", ["# Choices"], SEExplanationAnswerInvalidImplementation),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            ExplanationAnswer.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            ExplanationAnswer.model_validate(data)

    def test_round_trip(self) -> None:
        answer = ExplanationAnswer.model_validate(valid_data())

        dumped = answer.model_dump(mode="json", by_alias=True)

        assert dumped == valid_data()
        assert ExplanationAnswer.model_validate(dumped) == answer

    @pytest.mark.parametrize("exception", [SEExplanationAnswerInvalidExplain, SEExplanationAnswerInvalidImplementation])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidExplanationAnswerException)
        assert issubclass(SEInvalidExplanationAnswerException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        answer = ExplanationAnswer.model_validate(valid_data())

        with pytest.raises(ValidationError):
            answer.explain = "# Other"
