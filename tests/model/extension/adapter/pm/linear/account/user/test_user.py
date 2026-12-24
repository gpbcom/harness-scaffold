from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.account.user.exception import (
    SEInvalidLinearUserException,
    SELinearUserInvalidActive,
)
from hscaffold.model.extension.adapter.pm.linear.account.user.user import LinearUser


class TestLinearUser:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "id": "user-1",
        "name": "Ada Lovelace",
        "displayName": "ada",
        "email": "ada@example.com",
        "active": True,
    }

    @pytest.mark.parametrize("field", ["id", "name", "displayName", "email", "active"])
    def test_defaults(self, field: str) -> None:
        data = {key: value for key, value in self.VALID.items() if key != field}

        with pytest.raises(ValidationError):
            LinearUser.model_validate(data)

    def test_full_valid_construction(self) -> None:
        user = LinearUser.model_validate({**self.VALID, "active": False})

        assert user.id == "user-1"
        assert user.name == "Ada Lovelace"
        assert user.display_name == "ada"
        assert user.email == "ada@example.com"
        assert user.active is False

    def test_a_field_name_builds_an_equal_model(self) -> None:
        assert LinearUser.model_validate(
            {"id": "user-1", "name": "Ada Lovelace", "display_name": "ada", "email": "ada@example.com", "active": True}
        ) == LinearUser.model_validate(self.VALID)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("active", SELinearUserInvalidActive),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            LinearUser.model_validate({**self.VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("active", 0, SELinearUserInvalidActive),
            ("active", 1, SELinearUserInvalidActive),
            ("active", 1.0, SELinearUserInvalidActive),
            ("active", "true", SELinearUserInvalidActive),
            ("active", "", SELinearUserInvalidActive),
            ("active", None, SELinearUserInvalidActive),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as caught:
            LinearUser.model_validate({**self.VALID, field: value})

        assert isinstance(caught.value, SEInvalidLinearUserException)
        assert isinstance(caught.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearUserException, ValidationError)):
            LinearUser.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        user = LinearUser.model_validate(self.VALID)

        with pytest.raises(ValidationError):
            user.active = user.active

    def test_round_trip(self) -> None:
        user = LinearUser.model_validate(self.VALID)

        assert set(user.model_dump()) == {"id", "name", "displayName", "email", "active"}
        assert LinearUser.model_validate(user.model_dump()) == user
        assert LinearUser.model_validate_json(user.model_dump_json()) == user
