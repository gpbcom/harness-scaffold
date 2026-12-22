from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.screenshot.exception import (
    SEInvalidScreenshotException,
    SEScreenshotInvalidDevice,
    SEScreenshotInvalidInterface,
    SEScreenshotInvalidMockup,
    SEScreenshotInvalidOrigin,
    SEScreenshotInvalidPath,
    SEScreenshotInvalidPersona,
    SEScreenshotInvalidScreen,
    SEScreenshotInvalidSources,
    SEScreenshotInvalidState,
    SEScreenshotInvalidTheme,
)
from hscaffold.model.module.spec.screenshot.screenshot import Screenshot

DIGEST = "sha256:" + "a1" * 32

VALID: Dict[str, JsonValue] = {
    "path": "docs/screenshots/f06/s-f6-01-empty-desktop-dark.png",
    "origin": "mock-up",
    "screen": "S-F6-01",
    "state": "empty",
    "persona": "U1",
    "interface": "backoffice",
    "device": "desktop",
    "theme": "dark",
    "mockup": "docs/mockups/s-f6-01-empty-desktop.html",
    "sources": DIGEST,
}

REQUIRED = ["path", "origin", "screen", "state", "interface", "device", "theme", "mockup", "sources"]


def a_screenshot(**changes: JsonValue) -> Screenshot:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return Screenshot.model_validate(data)


class TestScreenshot:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "persona"}
        assert Screenshot.model_validate(values).persona is None

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            Screenshot.model_validate(values)

    def test_full_valid_construction(self) -> None:
        shot = Screenshot(
            path="a/b.png",
            origin=CaptureOrigin.APPLICATION,
            screen="S-F10-03",
            state="loaded-2",
            persona="U12",
            interface="portal",
            device="mobile",
            theme=" light ",
            mockup="a/b.html",
            sources=DIGEST,
        )
        assert (shot.path, shot.origin, shot.screen, shot.state) == (
            "a/b.png",
            CaptureOrigin.APPLICATION,
            "S-F10-03",
            "loaded-2",
        )
        assert (shot.persona, shot.interface, shot.device, shot.theme) == ("U12", "portal", "mobile", "light")
        assert (shot.mockup, shot.sources) == ("a/b.html", DIGEST)

    def test_an_origin_is_built_from_its_value(self) -> None:
        assert a_screenshot(origin="application").origin is CaptureOrigin.APPLICATION

    def test_none_becomes_the_default(self) -> None:
        assert a_screenshot(persona=None).persona is None

    @pytest.mark.parametrize("field", REQUIRED)
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidScreenshotException):
            a_screenshot(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEScreenshotInvalidPath),
            ("path", 3, SEScreenshotInvalidPath),
            ("path", "a/b.jpg", SEScreenshotInvalidPath),
            ("path", "a/b.html", SEScreenshotInvalidPath),
            ("origin", "", SEScreenshotInvalidOrigin),
            ("origin", 3, SEScreenshotInvalidOrigin),
            ("origin", "mock_up", SEScreenshotInvalidOrigin),
            ("screen", "", SEScreenshotInvalidScreen),
            ("screen", 3, SEScreenshotInvalidScreen),
            ("state", "", SEScreenshotInvalidState),
            ("state", 3, SEScreenshotInvalidState),
            ("persona", "", SEScreenshotInvalidPersona),
            ("persona", 3, SEScreenshotInvalidPersona),
            ("interface", "", SEScreenshotInvalidInterface),
            ("interface", 3, SEScreenshotInvalidInterface),
            ("device", "", SEScreenshotInvalidDevice),
            ("device", 3, SEScreenshotInvalidDevice),
            ("theme", "", SEScreenshotInvalidTheme),
            ("theme", 3, SEScreenshotInvalidTheme),
            ("mockup", "", SEScreenshotInvalidMockup),
            ("mockup", 3, SEScreenshotInvalidMockup),
            ("sources", "", SEScreenshotInvalidSources),
            ("sources", 3, SEScreenshotInvalidSources),
            ("sources", "sha256:abc", SEScreenshotInvalidSources),
            ("sources", "md5:" + "a" * 64, SEScreenshotInvalidSources),
            ("sources", "sha256:" + "A" * 64, SEScreenshotInvalidSources),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_screenshot(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_screenshot(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_screenshot().theme = "light"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEScreenshotInvalidDevice,
            SEScreenshotInvalidInterface,
            SEScreenshotInvalidMockup,
            SEScreenshotInvalidOrigin,
            SEScreenshotInvalidPath,
            SEScreenshotInvalidPersona,
            SEScreenshotInvalidScreen,
            SEScreenshotInvalidSources,
            SEScreenshotInvalidState,
            SEScreenshotInvalidTheme,
        ):
            assert issubclass(exception, SEInvalidScreenshotException)
        assert issubclass(SEInvalidScreenshotException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        shot = a_screenshot()
        assert Screenshot.model_validate(shot.model_dump()) == shot
        assert Screenshot.model_validate_json(shot.model_dump_json()) == shot
        assert Screenshot.model_validate(shot.model_dump(by_alias=True)) == shot
