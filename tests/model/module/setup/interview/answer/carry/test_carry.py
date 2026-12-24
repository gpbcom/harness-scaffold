from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.answer.carry.carry import AnswerCarry
from hscaffold.model.module.setup.interview.answer.carry.exception import (
    SEAnswerCarryInvalidKey,
    SEAnswerCarryInvalidValue,
    SEInvalidAnswerCarryException,
)
from hscaffold.model.module.setup.interview.model import InterviewModel


def a_carry() -> Dict[str, JsonValue]:
    return {"key": "git.host", "value": "gitlab"}


class TestAnswerCarry:
    def test_defaults(self) -> None:
        carry = AnswerCarry.model_validate(a_carry())

        assert carry.key == "git.host"
        assert carry.value == "gitlab"
        assert isinstance(carry, InterviewModel)

    def test_full_valid_construction(self) -> None:
        carry = AnswerCarry.model_validate({"key": " language.packs ", "value": [" python ", "typescript\n"]})

        assert carry.key == "language.packs"
        assert carry.value == ["python", "typescript"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("key", SEAnswerCarryInvalidKey), ("value", SEAnswerCarryInvalidValue)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = a_carry()
        data[field] = None

        with pytest.raises(exception):
            AnswerCarry.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", "", SEAnswerCarryInvalidKey),
            ("key", "   ", SEAnswerCarryInvalidKey),
            ("key", "git host", SEAnswerCarryInvalidKey),
            ("key", 5, SEAnswerCarryInvalidKey),
            ("value", "", SEAnswerCarryInvalidValue),
            ("value", "   ", SEAnswerCarryInvalidValue),
            ("value", 5, SEAnswerCarryInvalidValue),
            ("value", True, SEAnswerCarryInvalidValue),
            ("value", {"host": "gitlab"}, SEAnswerCarryInvalidValue),
            ("value", [""], SEAnswerCarryInvalidValue),
            ("value", ["python", "  "], SEAnswerCarryInvalidValue),
            ("value", ["python", 5], SEAnswerCarryInvalidValue),
            ("value", [True], SEAnswerCarryInvalidValue),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_carry()
        data[field] = value

        with pytest.raises(exception):
            AnswerCarry.model_validate(data)

    @pytest.mark.parametrize("exception", [SEAnswerCarryInvalidKey, SEAnswerCarryInvalidValue])
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAnswerCarryException)
        assert issubclass(SEInvalidAnswerCarryException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_carry()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            AnswerCarry.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        carry = AnswerCarry.model_validate(a_carry())

        with pytest.raises(ValidationError):
            carry.key = "git.remote"

    @pytest.mark.parametrize("value", ["gitlab", ["python", "typescript"]])
    def test_round_trip(self, value: Union[str, List[str]]) -> None:
        carry = AnswerCarry(key="git.host", value=value)

        assert AnswerCarry.model_validate(carry.model_dump()) == carry
        assert AnswerCarry.model_validate_json(carry.model_dump_json()) == carry
