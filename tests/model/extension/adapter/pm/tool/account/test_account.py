from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.extension.adapter.pm.tool.account.exception import (
    SEInvalidToolAccountException,
    SEToolAccountInvalidDisplayName,
    SEToolAccountInvalidHandle,
    SEToolAccountInvalidId,
)

VALID = {"id": "42", "display-name": "Ada Lovelace", "handle": "ada"}


class TestToolAccount:
    def test_defaults(self) -> None:
        account = ToolAccount(id="42", display_name="Ada")
        assert account.handle is None
        for missing in ("id", "display-name"):
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises((SEInvalidToolAccountException, ValidationError)):
                ToolAccount.model_validate(data)

    def test_full_valid_construction(self) -> None:
        by_key = ToolAccount.model_validate({"id": " 42 ", "display-name": " Ada ", "handle": " ada "})
        by_name = ToolAccount(id="42", display_name="Ada", handle="ada")
        assert by_key == by_name
        assert by_key.id == "42"
        assert by_key.display_name == "Ada"
        assert by_key.handle == "ada"

    def test_none_becomes_the_default(self) -> None:
        assert ToolAccount.model_validate({**VALID, "handle": None}).handle is None
        for field in ("id", "display-name"):
            with pytest.raises(SEInvalidToolAccountException):
                ToolAccount.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEToolAccountInvalidId),
            ("id", "   ", SEToolAccountInvalidId),
            ("id", 3, SEToolAccountInvalidId),
            ("display-name", "", SEToolAccountInvalidDisplayName),
            ("display-name", "   ", SEToolAccountInvalidDisplayName),
            ("display-name", 3, SEToolAccountInvalidDisplayName),
            ("handle", "", SEToolAccountInvalidHandle),
            ("handle", "   ", SEToolAccountInvalidHandle),
            ("handle", 3, SEToolAccountInvalidHandle),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ToolAccount.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidToolAccountException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidToolAccountException, ValidationError)):
            ToolAccount.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        account = ToolAccount.model_validate(VALID)
        assert set(account.model_dump()) == {"id", "display-name", "handle"}
        assert ToolAccount.model_validate(account.model_dump()) == account
        assert ToolAccount.model_validate_json(account.model_dump_json()) == account

    def test_the_model_is_frozen(self) -> None:
        account = ToolAccount.model_validate(VALID)
        with pytest.raises(ValidationError):
            account.handle = "x"
