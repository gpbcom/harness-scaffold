from __future__ import annotations

# Standard library imports
from typing import List, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.account.account import LinearAccount
from hscaffold.model.extension.adapter.pm.linear.account.exception import (
    SEInvalidLinearAccountException,
    SELinearAccountInvalidDisplayName,
    SELinearAccountInvalidEmail,
    SELinearAccountInvalidId,
    SELinearAccountInvalidName,
)


class TestLinearAccount:
    VALID = {
        "id": "u-1",
        "name": "Ada Lovelace",
        "displayName": "ada",
        "email": "ada@example.com",
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in LinearAccount.model_fields.values())
        with pytest.raises(ValidationError):
            LinearAccount.model_validate({})

    def test_full_valid_construction(self) -> None:
        account = LinearAccount.model_validate(self.VALID)
        assert account.id == "u-1"
        assert account.name == "Ada Lovelace"
        assert account.display_name == "ada"
        assert account.email == "ada@example.com"
        assert LinearAccount(id="u-1", name="Ada Lovelace", display_name="ada", email="ada@example.com") == account
        assert (
            LinearAccount.model_validate(
                {"id": "  u-1  ", "name": "  Ada Lovelace  ", "displayName": "  ada  ", "email": "  ada@example.com  "}
            )
            == account
        )

    @pytest.mark.parametrize(
        ("key", "label", "exception"),
        [
            ("id", "id", SELinearAccountInvalidId),
            ("name", "name", SELinearAccountInvalidName),
            ("displayName", "display name", SELinearAccountInvalidDisplayName),
            ("email", "email", SELinearAccountInvalidEmail),
        ],
    )
    def test_none_becomes_the_default(
        self, key: str, label: str, exception: Type[SEInvalidLinearAccountException]
    ) -> None:
        with pytest.raises(exception):
            LinearAccount.model_validate({**self.VALID, key: None})

    @pytest.mark.parametrize("value", ["", "   ", 5, True, ["x"]])
    @pytest.mark.parametrize(
        ("key", "label", "exception"),
        [
            ("id", "id", SELinearAccountInvalidId),
            ("name", "name", SELinearAccountInvalidName),
            ("displayName", "display name", SELinearAccountInvalidDisplayName),
            ("email", "email", SELinearAccountInvalidEmail),
        ],
    )
    def test_rejects_bad_values(
        self,
        key: str,
        label: str,
        exception: Type[SEInvalidLinearAccountException],
        value: Union[str, int, bool, List[str]],
    ) -> None:
        with pytest.raises(exception) as caught:
            LinearAccount.model_validate({**self.VALID, key: value})
        assert caught.value.cause == f"Invalid {label}: {value!r}."
        assert caught.value.action.startswith("Must be ")
        assert isinstance(caught.value, SEInvalidLinearAccountException)
        assert isinstance(caught.value, SEInvalidModelException)

    @pytest.mark.parametrize("key", ["colour", "token"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises((SEInvalidLinearAccountException, ValidationError)):
            LinearAccount.model_validate({**self.VALID, key: "value"})

    def test_round_trip(self) -> None:
        account = LinearAccount.model_validate(self.VALID)
        dumped = account.model_dump()
        assert set(dumped) == {"id", "name", "displayName", "email"}
        assert LinearAccount.model_validate(dumped) == account
        assert LinearAccount.model_validate_json(account.model_dump_json()) == account

    def test_the_model_is_frozen(self) -> None:
        account = LinearAccount.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            account.id = "other"
