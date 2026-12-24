from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.notion.user.exception import (
    SEInvalidNotionUserException,
    SENotionUserInvalidEmail,
    SENotionUserInvalidId,
    SENotionUserInvalidName,
    SENotionUserInvalidPerson,
)
from hscaffold.model.extension.adapter.pm.notion.user.user import NotionUser

REQUIRED = {"id": "u1"}
FULL = {"id": "u1", "name": "Ada", "email": "ada@example.com", "person": True}


class TestNotionUser:
    def test_defaults(self) -> None:
        user = NotionUser.model_validate(REQUIRED)
        assert user.name is None
        assert user.email is None
        assert user.person is False
        with pytest.raises((SEInvalidNotionUserException, ValidationError)):
            NotionUser.model_validate({})

    def test_full_valid_construction(self) -> None:
        user = NotionUser.model_validate({**FULL, "id": " u1 ", "name": " Ada ", "email": " ada@example.com "})
        assert user.id == "u1"
        assert user.name == "Ada"
        assert user.email == "ada@example.com"
        assert user.person is True

    def test_an_empty_name_is_kept_for_an_unnamed_user(self) -> None:
        assert NotionUser.model_validate({**REQUIRED, "name": "  "}).name == ""

    def test_none_becomes_the_default(self) -> None:
        user = NotionUser.model_validate({**REQUIRED, "name": None, "email": None, "person": None})
        assert user == NotionUser.model_validate(REQUIRED)
        assert user.person is False
        with pytest.raises(SENotionUserInvalidId):
            NotionUser.model_validate({"id": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SENotionUserInvalidId),
            ("id", "  ", SENotionUserInvalidId),
            ("id", 3, SENotionUserInvalidId),
            ("name", 3, SENotionUserInvalidName),
            ("name", True, SENotionUserInvalidName),
            ("name", ["Ada"], SENotionUserInvalidName),
            ("email", "", SENotionUserInvalidEmail),
            ("email", "  ", SENotionUserInvalidEmail),
            ("email", 3, SENotionUserInvalidEmail),
            ("person", 1, SENotionUserInvalidPerson),
            ("person", 0, SENotionUserInvalidPerson),
            ("person", "yes", SENotionUserInvalidPerson),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            NotionUser.model_validate({**REQUIRED, field: value})
        assert isinstance(raised.value, SEInvalidNotionUserException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidNotionUserException, ValidationError)):
            NotionUser.model_validate({**REQUIRED, "colour": "red"})

    def test_round_trip(self) -> None:
        user = NotionUser.model_validate(FULL)
        assert NotionUser.model_validate(user.model_dump()) == user
        assert NotionUser.model_validate_json(user.model_dump_json()) == user

    def test_the_model_is_frozen(self) -> None:
        user = NotionUser.model_validate(REQUIRED)
        with pytest.raises(ValidationError):
            user.person = True
