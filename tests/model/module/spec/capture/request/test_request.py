from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.exception import (
    SECaptureRequestInvalidClock,
    SECaptureRequestInvalidDevice,
    SECaptureRequestInvalidEngine,
    SECaptureRequestInvalidInterface,
    SECaptureRequestInvalidKind,
    SECaptureRequestInvalidLocale,
    SECaptureRequestInvalidOrigin,
    SECaptureRequestInvalidOutput,
    SECaptureRequestInvalidScreen,
    SECaptureRequestInvalidState,
    SECaptureRequestInvalidTarget,
    SECaptureRequestInvalidTheme,
    SECaptureRequestInvalidTimeoutS,
    SECaptureRequestInvalidTimezone,
    SEInvalidCaptureRequestException,
)
from hscaffold.model.module.spec.capture.request.request import CaptureRequest

VALID: Dict[str, JsonValue] = {
    "interface": "web-app",
    "kind": "web",
    "engine": "browser",
    "origin": "mock-up",
    "target": "mockups/s-f6-01.html",
    "screen": "S-F6-01",
    "state": "empty",
    "device": {"name": "mobile", "mobile": True},
    "theme": "light",
    "locale": "en-GB",
    "timezone": "Europe/London",
    "clock": "2026-01-01T09:00:00Z",
    "output": "shots/s-f6-01.png",
    "timeout_s": 30,
}

STRINGS = ["interface", "target", "screen", "state", "theme", "locale", "timezone", "clock", "output"]
REQUIRED = list(VALID)


def a_request(**changes: JsonValue) -> CaptureRequest:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return CaptureRequest.model_validate(data)


class TestCaptureRequest:
    def test_defaults(self) -> None:
        assert CaptureRequest.TIMEOUT_S_MIN == 1
        result = a_request()
        assert result.kind is InterfaceKind.WEB
        assert result.origin is CaptureOrigin.MOCK_UP

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            CaptureRequest.model_validate(values)

    def test_full_valid_construction(self) -> None:
        result = a_request(interface=" web-app ")
        assert result.interface == "web-app"
        assert result.engine is InterfaceEngine.BROWSER
        assert result.target == "mockups/s-f6-01.html"
        assert (result.screen, result.state, result.theme) == ("S-F6-01", "empty", "light")
        assert (result.locale, result.timezone) == ("en-GB", "Europe/London")
        assert result.clock == "2026-01-01T09:00:00Z"
        assert result.output == "shots/s-f6-01.png"
        assert result.timeout_s == 30
        assert result.device.name == "mobile"
        assert result.device.mobile is True

    def test_a_device_is_accepted_as_a_device_config(self) -> None:
        device = DeviceConfig.model_validate({"name": "tablet", "width-px": 768, "height-px": 1024})
        assert a_request(device=device.model_dump(by_alias=True)).device == device

    def test_a_device_config_instance_is_accepted(self) -> None:
        device = DeviceConfig.model_validate({"name": "desktop", "width-px": 1440, "height-px": 900})
        assert CaptureRequest.model_validate({**VALID, "device": device}).device == device

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEInvalidCaptureRequestException):
            a_request(timeout_s=None)

    @pytest.mark.parametrize("field", REQUIRED)
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidCaptureRequestException):
            a_request(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("interface", "", SECaptureRequestInvalidInterface),
            ("interface", 3, SECaptureRequestInvalidInterface),
            ("kind", "tv", SECaptureRequestInvalidKind),
            ("kind", 3, SECaptureRequestInvalidKind),
            ("engine", "quantum", SECaptureRequestInvalidEngine),
            ("engine", 3, SECaptureRequestInvalidEngine),
            ("origin", "cloud", SECaptureRequestInvalidOrigin),
            ("origin", 3, SECaptureRequestInvalidOrigin),
            ("target", "  ", SECaptureRequestInvalidTarget),
            ("target", 3, SECaptureRequestInvalidTarget),
            ("screen", "", SECaptureRequestInvalidScreen),
            ("screen", 3, SECaptureRequestInvalidScreen),
            ("state", "", SECaptureRequestInvalidState),
            ("state", 3, SECaptureRequestInvalidState),
            ("device", 3, SECaptureRequestInvalidDevice),
            ("device", "mobile", SECaptureRequestInvalidDevice),
            ("device", {"name": ""}, SECaptureRequestInvalidDevice),
            ("theme", "", SECaptureRequestInvalidTheme),
            ("theme", 3, SECaptureRequestInvalidTheme),
            ("locale", "", SECaptureRequestInvalidLocale),
            ("locale", 3, SECaptureRequestInvalidLocale),
            ("timezone", "", SECaptureRequestInvalidTimezone),
            ("timezone", 3, SECaptureRequestInvalidTimezone),
            ("clock", "", SECaptureRequestInvalidClock),
            ("clock", 3, SECaptureRequestInvalidClock),
            ("output", "", SECaptureRequestInvalidOutput),
            ("output", 3, SECaptureRequestInvalidOutput),
            ("timeout_s", 0, SECaptureRequestInvalidTimeoutS),
            ("timeout_s", -5, SECaptureRequestInvalidTimeoutS),
            ("timeout_s", True, SECaptureRequestInvalidTimeoutS),
            ("timeout_s", "30", SECaptureRequestInvalidTimeoutS),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_request(**{field: bad})

    def test_a_bool_timeout_is_refused(self) -> None:
        with pytest.raises(SECaptureRequestInvalidTimeoutS):
            a_request(timeout_s=True)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_request(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_request().theme = "dark"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SECaptureRequestInvalidClock,
            SECaptureRequestInvalidDevice,
            SECaptureRequestInvalidEngine,
            SECaptureRequestInvalidInterface,
            SECaptureRequestInvalidKind,
            SECaptureRequestInvalidLocale,
            SECaptureRequestInvalidOrigin,
            SECaptureRequestInvalidOutput,
            SECaptureRequestInvalidScreen,
            SECaptureRequestInvalidState,
            SECaptureRequestInvalidTarget,
            SECaptureRequestInvalidTheme,
            SECaptureRequestInvalidTimeoutS,
            SECaptureRequestInvalidTimezone,
        ):
            assert issubclass(exception, SEInvalidCaptureRequestException)
        assert issubclass(SEInvalidCaptureRequestException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        result = a_request()
        dumped = result.model_dump(by_alias=True)
        assert "timeout-s" in dumped
        assert CaptureRequest.model_validate(dumped) == result
        assert CaptureRequest.model_validate_json(result.model_dump_json(by_alias=True)) == result
