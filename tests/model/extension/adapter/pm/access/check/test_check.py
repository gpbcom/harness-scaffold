from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.access.check.exception import (
    SEAccessCheckInvalidAccount,
    SEAccessCheckInvalidGranted,
    SEAccessCheckInvalidNeeded,
    SEInvalidAccessCheckException,
)
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.extension.adapter.pm.tool.account.exception import SEToolAccountInvalidId

VALID = {
    "account": {"id": "42", "display-name": "Ada", "handle": "ada"},
    "granted": ["read", "write"],
    "needed": ["read", "admin"],
}


class TestAccessCheck:
    def test_defaults(self) -> None:
        check = AccessCheck()
        assert check.account is None
        assert check.granted == []
        assert check.needed == []
        assert check.missing == []

    def test_full_valid_construction(self) -> None:
        check = AccessCheck.model_validate({**VALID, "granted": [" read ", "write"]})
        assert check.account == ToolAccount(id="42", display_name="Ada", handle="ada")
        assert check.granted == ["read", "write"]
        assert check.needed == ["read", "admin"]
        by_name = AccessCheck(account=ToolAccount(id="42", display_name="Ada"), granted=["a"], needed=["b"])
        assert by_name.account is not None
        assert by_name.account.id == "42"

    def test_none_becomes_the_default(self) -> None:
        check = AccessCheck.model_validate({"account": None, "granted": None, "needed": None})
        assert check == AccessCheck()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("account", 3, SEAccessCheckInvalidAccount),
            ("account", "ada", SEAccessCheckInvalidAccount),
            ("account", ["x"], SEAccessCheckInvalidAccount),
            ("account", {"id": "", "display-name": "Ada"}, SEToolAccountInvalidId),
            ("granted", "read", SEAccessCheckInvalidGranted),
            ("granted", [3], SEAccessCheckInvalidGranted),
            ("granted", [""], SEAccessCheckInvalidGranted),
            ("granted", ["  "], SEAccessCheckInvalidGranted),
            ("needed", "read", SEAccessCheckInvalidNeeded),
            ("needed", [3], SEAccessCheckInvalidNeeded),
            ("needed", [""], SEAccessCheckInvalidNeeded),
            ("needed", ["  "], SEAccessCheckInvalidNeeded),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            AccessCheck.model_validate({**VALID, field: value})
        if exception is not SEToolAccountInvalidId:
            assert isinstance(raised.value, SEInvalidAccessCheckException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_missing_keeps_the_order_of_needed(self) -> None:
        check = AccessCheck(granted=["b"], needed=["d", "b", "a", "c"])
        assert check.missing == ["d", "a", "c"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidAccessCheckException, ValidationError)):
            AccessCheck.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        check = AccessCheck.model_validate(VALID)
        assert set(check.model_dump()) == {"account", "granted", "needed"}
        assert AccessCheck.model_validate(check.model_dump()) == check
        assert AccessCheck.model_validate_json(check.model_dump_json()) == check

    def test_the_model_is_frozen(self) -> None:
        check = AccessCheck.model_validate(VALID)
        with pytest.raises(ValidationError):
            check.granted = []
