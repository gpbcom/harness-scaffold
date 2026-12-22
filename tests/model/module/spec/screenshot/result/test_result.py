from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.screenshot.enums import ScreenshotOutcome
from hscaffold.model.module.spec.screenshot.result.exception import (
    SEInvalidScreenshotResultException,
    SEScreenshotResultInvalidDevice,
    SEScreenshotResultInvalidMessage,
    SEScreenshotResultInvalidOutcome,
    SEScreenshotResultInvalidPath,
    SEScreenshotResultInvalidPersona,
    SEScreenshotResultInvalidScreen,
    SEScreenshotResultInvalidState,
    SEScreenshotResultInvalidTheme,
)
from hscaffold.model.module.spec.screenshot.result.result import ScreenshotResult

VALID: Dict[str, JsonValue] = {
    "path": "shots/s-f6-01.png",
    "screen": "S-F6-01",
    "state": "empty",
    "persona": "U1",
    "device": "desktop",
    "theme": "dark",
    "outcome": "written",
    "message": "Taken.",
}

REQUIRED = ["path", "screen", "state", "device", "theme", "outcome"]


def a_result(**changes: JsonValue) -> ScreenshotResult:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return ScreenshotResult.model_validate(data)


class TestScreenshotResult:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key not in ("persona", "message")}
        result = ScreenshotResult.model_validate(values)
        assert result.persona is None
        assert result.message is None

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            ScreenshotResult.model_validate(values)

    def test_full_valid_construction(self) -> None:
        result = ScreenshotResult(
            path="a.png",
            screen="S-F1-01",
            state="ok",
            persona="U2",
            device="mobile",
            theme="light",
            outcome=ScreenshotOutcome.NOT_CAPTURED,
            message=" Engine missing. ",
        )
        assert (result.path, result.screen, result.state) == ("a.png", "S-F1-01", "ok")
        assert (result.persona, result.device, result.theme) == ("U2", "mobile", "light")
        assert result.outcome is ScreenshotOutcome.NOT_CAPTURED
        assert result.message == "Engine missing."

    @pytest.mark.parametrize("outcome", ["failed", "kept", "not-captured", "written"])
    def test_an_outcome_is_built_from_its_value(self, outcome: str) -> None:
        assert a_result(outcome=outcome).outcome is ScreenshotOutcome(outcome)

    def test_none_becomes_the_default(self) -> None:
        result = a_result(persona=None, message=None)
        assert result.persona is None
        assert result.message is None

    @pytest.mark.parametrize("field", REQUIRED)
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidScreenshotResultException):
            a_result(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEScreenshotResultInvalidPath),
            ("path", 3, SEScreenshotResultInvalidPath),
            ("screen", "", SEScreenshotResultInvalidScreen),
            ("screen", 3, SEScreenshotResultInvalidScreen),
            ("state", "", SEScreenshotResultInvalidState),
            ("state", 3, SEScreenshotResultInvalidState),
            ("device", "", SEScreenshotResultInvalidDevice),
            ("device", 3, SEScreenshotResultInvalidDevice),
            ("theme", "", SEScreenshotResultInvalidTheme),
            ("theme", 3, SEScreenshotResultInvalidTheme),
            ("persona", 3, SEScreenshotResultInvalidPersona),
            ("outcome", "lost", SEScreenshotResultInvalidOutcome),
            ("outcome", 3, SEScreenshotResultInvalidOutcome),
            ("outcome", "", SEScreenshotResultInvalidOutcome),
            ("message", 3, SEScreenshotResultInvalidMessage),
            ("message", ["a"], SEScreenshotResultInvalidMessage),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_result(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_result(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_result().state = "full"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEScreenshotResultInvalidDevice,
            SEScreenshotResultInvalidMessage,
            SEScreenshotResultInvalidOutcome,
            SEScreenshotResultInvalidPath,
            SEScreenshotResultInvalidPersona,
            SEScreenshotResultInvalidScreen,
            SEScreenshotResultInvalidState,
            SEScreenshotResultInvalidTheme,
        ):
            assert issubclass(exception, SEInvalidScreenshotResultException)
        assert issubclass(SEInvalidScreenshotResultException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        result = a_result()
        assert ScreenshotResult.model_validate(result.model_dump()) == result
        assert ScreenshotResult.model_validate_json(result.model_dump_json()) == result
        assert ScreenshotResult.model_validate(result.model_dump(by_alias=True)) == result
