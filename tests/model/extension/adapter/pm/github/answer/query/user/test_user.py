from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.user.exception import (
    SEInvalidUserAnswerException,
    SEUserAnswerInvalidUser,
)
from hscaffold.model.extension.adapter.pm.github.answer.query.user.user import UserAnswer
from hscaffold.model.extension.adapter.pm.github.node.user.user import UserNode
from tests.model.extension.adapter.pm.github.helpers import a_user

VALID = {"user": a_user()}


class TestUserAnswer:
    def test_it_is_the_answer_to_the_user_document(self) -> None:
        assert UserAnswer.DOCUMENT == "User"
        assert issubclass(UserAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        assert UserAnswer().user is None
        assert UserAnswer.model_validate({}).user is None

    def test_full_valid_construction(self) -> None:
        by_key = UserAnswer.model_validate({"user": {**a_user(), "login": " octocat "}})
        by_name = UserAnswer(user=UserNode.model_validate(a_user()))
        assert by_key == by_name
        assert by_key.user is not None
        assert by_key.user.id == "user-1"
        assert by_key.user.login == "octocat"
        assert by_key.user.name == "The Octocat"

    def test_none_becomes_the_default(self) -> None:
        assert UserAnswer.model_validate({"user": None}).user is None

    def test_an_empty_object_becomes_none(self) -> None:
        assert UserAnswer.model_validate({"user": {}}).user is None

    @pytest.mark.parametrize("value", [[], "x", 3, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEUserAnswerInvalidUser) as raised:
            UserAnswer.model_validate({"user": value})
        assert isinstance(raised.value, SEInvalidUserAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            UserAnswer.model_validate({**VALID, "colour": "red"})
        with pytest.raises(ValidationError):
            UserAnswer.model_validate({"user": {**a_user(), "colour": "red"}})

    def test_round_trip(self) -> None:
        answer = UserAnswer.model_validate(VALID)
        assert answer.model_dump() == VALID
        assert UserAnswer.model_validate(answer.model_dump()) == answer
        assert UserAnswer.model_validate_json(answer.model_dump_json()) == answer
        empty = UserAnswer()
        assert empty.model_dump() == {"user": None}
        assert UserAnswer.model_validate(empty.model_dump()) == empty
