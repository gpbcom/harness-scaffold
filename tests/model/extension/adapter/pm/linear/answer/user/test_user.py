from __future__ import annotations

from typing import Dict, List, Tuple, Type, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.user.exception import (
    SEInvalidLinearUsersAnswerException,
    SELinearUsersAnswerInvalidUsers,
)
from hscaffold.model.extension.adapter.pm.linear.answer.user.user import LinearUsersAnswer

VALID: Dict[str, JsonValue] = {
    "users": {
        "nodes": [{"id": "user-1", "name": "Ada Lovelace", "displayName": "ada", "email": "ada@x.org", "active": True}],
        "pageInfo": {"hasNextPage": True, "endCursor": "cursor-1"},
    }
}
BY_NAME: Dict[str, JsonValue] = {
    "users": {
        "nodes": [
            {"id": "user-1", "name": "Ada Lovelace", "display_name": "ada", "email": "ada@x.org", "active": True}
        ],
        "page_info": {"has_next_page": True, "end_cursor": "cursor-1"},
    }
}
BAD_VALUES: Tuple[JsonValue, ...] = (None, True, 7, 1.5, "", "user-1", [])


class TestLinearUsersAnswer:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            LinearUsersAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearUsersAnswer.model_validate(VALID)

        assert [user.id for user in answer.users.nodes] == ["user-1"]
        assert answer.users.nodes[0].display_name == "ada"
        assert answer.users.nodes[0].active is True
        assert answer.users.page_info.has_next_page is True
        assert answer.users.page_info.end_cursor == "cursor-1"
        assert LinearUsersAnswer.model_validate(BY_NAME) == answer
        assert LinearUsersAnswer(users=answer.users) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearUsersAnswerInvalidUsers):
            LinearUsersAnswer.model_validate({"users": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [("users", value, SELinearUsersAnswerInvalidUsers) for value in BAD_VALUES],
    )
    def test_rejects_bad_values(
        self,
        field: str,
        value: Union[bool, int, float, str, List[str], None],
        exception: Type[SEInvalidLinearUsersAnswerException],
    ) -> None:
        with pytest.raises(exception) as raised:
            LinearUsersAnswer.model_validate({**VALID, field: value})

        assert isinstance(raised.value, SEInvalidLinearUsersAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearUsersAnswerException, ValidationError)):
            LinearUsersAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearUsersAnswer.model_validate(VALID)

        assert set(answer.model_dump()) == {"users"}
        assert LinearUsersAnswer.model_validate(answer.model_dump()) == answer
        assert LinearUsersAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearUsersAnswer.model_validate(VALID)

        with pytest.raises(ValidationError):
            answer.users = answer.users
