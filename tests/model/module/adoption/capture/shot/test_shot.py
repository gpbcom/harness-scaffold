from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.capture.shot.exception import (
    SEApplicationShotInvalidAccount,
    SEApplicationShotInvalidDevice,
    SEApplicationShotInvalidInterface,
    SEApplicationShotInvalidPath,
    SEApplicationShotInvalidRoute,
    SEApplicationShotInvalidScreen,
    SEApplicationShotInvalidSources,
    SEApplicationShotInvalidState,
    SEApplicationShotInvalidTheme,
    SEInvalidApplicationShotException,
)
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot


def the_values() -> Dict[str, JsonValue]:
    return {
        "path": "shots/shop/orders.png",
        "screen": "Orders",
        "route": "/orders",
        "state": "empty",
        "interface": "shop",
        "device": "desktop",
        "theme": "light",
        "sources": "sha256:" + "0a" * 32,
    }


class TestApplicationShot:
    def test_defaults(self) -> None:
        shot = ApplicationShot.model_validate(the_values())
        assert shot.account is None
        assert ApplicationShot.SOURCES_PATTERN == r"^sha256:[0-9a-f]{64}$"

    def test_full_valid_construction(self) -> None:
        shot = ApplicationShot(
            path="shots/shop/orders.png",
            screen="Orders",
            route="/orders",
            state="empty",
            account="admin",
            interface="shop",
            device="desktop",
            theme="light",
            sources="sha256:" + "f" * 64,
        )
        assert (shot.path, shot.screen, shot.route) == ("shots/shop/orders.png", "Orders", "/orders")
        assert (shot.state, shot.account, shot.interface) == ("empty", "admin", "shop")
        assert (shot.device, shot.theme, shot.sources) == ("desktop", "light", "sha256:" + "f" * 64)

    def test_none_becomes_the_default(self) -> None:
        shot = ApplicationShot.model_validate({**the_values(), "account": None})
        assert shot.account is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEApplicationShotInvalidPath),
            ("path", None, SEApplicationShotInvalidPath),
            ("path", True, SEApplicationShotInvalidPath),
            ("screen", "", SEApplicationShotInvalidScreen),
            ("screen", None, SEApplicationShotInvalidScreen),
            ("screen", True, SEApplicationShotInvalidScreen),
            ("route", "orders", SEApplicationShotInvalidRoute),
            ("route", "", SEApplicationShotInvalidRoute),
            ("route", None, SEApplicationShotInvalidRoute),
            ("route", True, SEApplicationShotInvalidRoute),
            ("state", "  ", SEApplicationShotInvalidState),
            ("state", None, SEApplicationShotInvalidState),
            ("state", 3, SEApplicationShotInvalidState),
            ("account", "", SEApplicationShotInvalidAccount),
            ("account", True, SEApplicationShotInvalidAccount),
            ("interface", "", SEApplicationShotInvalidInterface),
            ("interface", None, SEApplicationShotInvalidInterface),
            ("interface", True, SEApplicationShotInvalidInterface),
            ("device", "", SEApplicationShotInvalidDevice),
            ("device", None, SEApplicationShotInvalidDevice),
            ("device", True, SEApplicationShotInvalidDevice),
            ("theme", "", SEApplicationShotInvalidTheme),
            ("theme", None, SEApplicationShotInvalidTheme),
            ("theme", True, SEApplicationShotInvalidTheme),
            ("sources", "", SEApplicationShotInvalidSources),
            ("sources", None, SEApplicationShotInvalidSources),
            ("sources", True, SEApplicationShotInvalidSources),
            ("sources", "0a" * 32, SEApplicationShotInvalidSources),
            ("sources", "sha1:" + "0" * 64, SEApplicationShotInvalidSources),
            ("sources", "sha256:" + "0" * 63, SEApplicationShotInvalidSources),
            ("sources", "sha256:" + "0" * 65, SEApplicationShotInvalidSources),
            ("sources", "sha256:" + "A" * 64, SEApplicationShotInvalidSources),
            ("sources", "sha256:" + "g" * 64, SEApplicationShotInvalidSources),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ApplicationShot.model_validate({**the_values(), field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ApplicationShot.model_validate({**the_values(), "colour": "red"})

    def test_round_trip(self) -> None:
        shot = ApplicationShot.model_validate({**the_values(), "account": "admin"})
        assert ApplicationShot.model_validate(shot.model_dump(by_alias=True)) == shot
        assert ApplicationShot.model_validate_json(shot.model_dump_json(by_alias=True)) == shot

    @pytest.mark.parametrize(
        "path",
        [
            "/shots/orders.png",
            "C:/shots/orders.png",
            "c:orders.png",
            "../orders.png",
            "shots/../orders.png",
            "shots\\orders.png",
            "shots/orders.jpg",
            "shots/orders",
            "shots/orders.png/",
        ],
    )
    def test_a_path_that_is_not_a_relative_png_path_is_refused(self, path: str) -> None:
        with pytest.raises(SEApplicationShotInvalidPath):
            ApplicationShot.model_validate({**the_values(), "path": path})

    @pytest.mark.parametrize("path", ["orders.png", "shots/shop/desktop/orders.png", "shots/version..2.png"])
    def test_a_relative_png_path_is_accepted(self, path: str) -> None:
        assert ApplicationShot.model_validate({**the_values(), "path": path}).path == path

    def test_the_keys_are_written_in_kebab_case(self) -> None:
        dumped = ApplicationShot.model_validate(the_values()).model_dump(by_alias=True)
        assert set(dumped) == {*the_values(), "account"}

    def test_strings_are_stripped(self) -> None:
        padded = {key: f" {value} " for key, value in the_values().items()}
        assert ApplicationShot.model_validate(padded) == ApplicationShot.model_validate(the_values())

    def test_the_model_is_frozen(self) -> None:
        shot = ApplicationShot.model_validate(the_values())
        with pytest.raises(ValidationError):
            shot.path = "home.png"

    @pytest.mark.parametrize(
        "exception",
        [
            SEApplicationShotInvalidAccount,
            SEApplicationShotInvalidDevice,
            SEApplicationShotInvalidInterface,
            SEApplicationShotInvalidPath,
            SEApplicationShotInvalidRoute,
            SEApplicationShotInvalidScreen,
            SEApplicationShotInvalidSources,
            SEApplicationShotInvalidState,
            SEApplicationShotInvalidTheme,
        ],
    )
    def test_every_exception_is_an_error_of_the_model(self, exception: Type[SEInvalidApplicationShotException]) -> None:
        assert issubclass(exception, SEInvalidApplicationShotException)
        assert issubclass(SEInvalidApplicationShotException, SEInvalidModelException)
