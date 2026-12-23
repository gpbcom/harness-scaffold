from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.capture.target.exception import (
    SEApplicationTargetInvalidAccount,
    SEApplicationTargetInvalidInterface,
    SEApplicationTargetInvalidRoute,
    SEApplicationTargetInvalidScreen,
    SEApplicationTargetInvalidState,
    SEInvalidApplicationTargetException,
)
from hscaffold.model.module.adoption.capture.target.target import ApplicationTarget


def the_values() -> Dict[str, JsonValue]:
    return {"screen": "Orders", "route": "/orders", "state": "empty", "interface": "shop"}


class TestApplicationTarget:
    def test_defaults(self) -> None:
        target = ApplicationTarget.model_validate(the_values())
        assert target.account is None

    def test_full_valid_construction(self) -> None:
        target = ApplicationTarget(screen="Orders", route="/orders", state="empty", account="admin", interface="shop")
        assert (target.screen, target.route, target.state) == ("Orders", "/orders", "empty")
        assert (target.account, target.interface) == ("admin", "shop")

    def test_none_becomes_the_default(self) -> None:
        target = ApplicationTarget.model_validate({**the_values(), "account": None})
        assert target.account is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("screen", "", SEApplicationTargetInvalidScreen),
            ("screen", "   ", SEApplicationTargetInvalidScreen),
            ("screen", None, SEApplicationTargetInvalidScreen),
            ("screen", True, SEApplicationTargetInvalidScreen),
            ("screen", 3, SEApplicationTargetInvalidScreen),
            ("route", "", SEApplicationTargetInvalidRoute),
            ("route", "orders", SEApplicationTargetInvalidRoute),
            ("route", None, SEApplicationTargetInvalidRoute),
            ("route", True, SEApplicationTargetInvalidRoute),
            ("route", ["/orders"], SEApplicationTargetInvalidRoute),
            ("state", "", SEApplicationTargetInvalidState),
            ("state", None, SEApplicationTargetInvalidState),
            ("state", True, SEApplicationTargetInvalidState),
            ("account", "", SEApplicationTargetInvalidAccount),
            ("account", "  ", SEApplicationTargetInvalidAccount),
            ("account", True, SEApplicationTargetInvalidAccount),
            ("account", 3, SEApplicationTargetInvalidAccount),
            ("interface", "", SEApplicationTargetInvalidInterface),
            ("interface", None, SEApplicationTargetInvalidInterface),
            ("interface", True, SEApplicationTargetInvalidInterface),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ApplicationTarget.model_validate({**the_values(), field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ApplicationTarget.model_validate({**the_values(), "colour": "red"})

    def test_round_trip(self) -> None:
        target = ApplicationTarget.model_validate({**the_values(), "account": "admin"})
        assert ApplicationTarget.model_validate(target.model_dump(by_alias=True)) == target
        assert ApplicationTarget.model_validate_json(target.model_dump_json(by_alias=True)) == target

    def test_the_keys_are_written_in_kebab_case(self) -> None:
        dumped = ApplicationTarget.model_validate(the_values()).model_dump(by_alias=True)
        assert set(dumped) == {"screen", "route", "state", "account", "interface"}

    def test_strings_are_stripped(self) -> None:
        target = ApplicationTarget.model_validate(
            {
                "screen": " Orders ",
                "route": " /orders ",
                "state": " empty ",
                "account": " admin ",
                "interface": " shop ",
            }
        )
        assert target == ApplicationTarget.model_validate({**the_values(), "account": "admin"})

    def test_the_model_is_frozen(self) -> None:
        target = ApplicationTarget.model_validate(the_values())
        with pytest.raises(ValidationError):
            target.screen = "Home"

    @pytest.mark.parametrize(
        "exception",
        [
            SEApplicationTargetInvalidAccount,
            SEApplicationTargetInvalidInterface,
            SEApplicationTargetInvalidRoute,
            SEApplicationTargetInvalidScreen,
            SEApplicationTargetInvalidState,
        ],
    )
    def test_every_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidApplicationTargetException]
    ) -> None:
        assert issubclass(exception, SEInvalidApplicationTargetException)
        assert issubclass(SEInvalidApplicationTargetException, SEInvalidModelException)
