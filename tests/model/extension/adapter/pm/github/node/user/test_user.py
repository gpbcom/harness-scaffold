from __future__ import annotations

from typing import Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.user.exception import (
    SEInvalidUserNodeException,
    SEUserNodeInvalidId,
    SEUserNodeInvalidLogin,
    SEUserNodeInvalidName,
)
from hscaffold.model.extension.adapter.pm.github.node.user.user import UserNode
from tests.model.extension.adapter.pm.github.helpers import a_user


class TestUserNode:
    def test_defaults(self) -> None:
        assert UserNode(id="user-1", login="octocat").name is None
        for missing in ("id", "login"):
            data = {key: value for key, value in a_user().items() if key != missing}
            with pytest.raises(ValidationError):
                UserNode.model_validate(data)

    def test_full_valid_construction(self) -> None:
        user = UserNode.model_validate({"id": " user-1 ", "login": " octocat ", "name": " The Octocat "})
        assert user.id == "user-1"
        assert user.login == "octocat"
        assert user.name == "The Octocat"
        assert user == UserNode(id="user-1", login="octocat", name="The Octocat")

    @pytest.mark.parametrize("blank", ["", "   "])
    def test_a_blank_name_becomes_none(self, blank: str) -> None:
        assert UserNode.model_validate({**a_user(), "name": blank}).name is None

    def test_none_becomes_the_default(self) -> None:
        assert UserNode.model_validate({**a_user(), "name": None}).name is None
        for field, exception in (("id", SEUserNodeInvalidId), ("login", SEUserNodeInvalidLogin)):
            with pytest.raises(exception):
                UserNode.model_validate({**a_user(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 1, SEUserNodeInvalidId),
            ("id", True, SEUserNodeInvalidId),
            ("id", [], SEUserNodeInvalidId),
            ("id", {}, SEUserNodeInvalidId),
            ("id", "", SEUserNodeInvalidId),
            ("id", "   ", SEUserNodeInvalidId),
            ("login", 1, SEUserNodeInvalidLogin),
            ("login", True, SEUserNodeInvalidLogin),
            ("login", [], SEUserNodeInvalidLogin),
            ("login", {}, SEUserNodeInvalidLogin),
            ("login", "", SEUserNodeInvalidLogin),
            ("login", "   ", SEUserNodeInvalidLogin),
            ("name", 1, SEUserNodeInvalidName),
            ("name", True, SEUserNodeInvalidName),
            ("name", [], SEUserNodeInvalidName),
            ("name", {}, SEUserNodeInvalidName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            UserNode.model_validate({**a_user(), field: value})
        assert isinstance(raised.value, SEInvalidUserNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            UserNode.model_validate({**a_user(), "email": "octocat@example.com"})

    def test_round_trip(self) -> None:
        user = UserNode.model_validate(a_user())
        assert user.model_dump() == a_user()
        assert UserNode.model_validate(user.model_dump()) == user
        assert UserNode.model_validate_json(user.model_dump_json()) == user
