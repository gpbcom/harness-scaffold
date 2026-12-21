from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.mockup.enums import MockupOutcome
from hscaffold.model.module.spec.mockup.result.exception import (
    SEInvalidMockupResultException,
    SEMockupResultInvalidDevice,
    SEMockupResultInvalidMessage,
    SEMockupResultInvalidOutcome,
    SEMockupResultInvalidPath,
    SEMockupResultInvalidPersona,
    SEMockupResultInvalidScreen,
    SEMockupResultInvalidState,
)
from hscaffold.model.module.spec.mockup.result.result import MockupResult

VALID: Dict[str, JsonValue] = {
    "path": "mockups/s-f6-01.html",
    "screen": "S-F6-01",
    "state": "empty",
    "device": "desktop",
    "persona": "U1",
    "outcome": "written",
    "message": "Drawn.",
}

REQUIRED = ["path", "screen", "state", "device", "outcome"]


def a_result(**changes: JsonValue) -> MockupResult:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return MockupResult.model_validate(data)


class TestMockupResult:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key not in ("persona", "message")}
        result = MockupResult.model_validate(values)
        assert result.persona is None
        assert result.message is None

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            MockupResult.model_validate(values)

    def test_full_valid_construction(self) -> None:
        result = MockupResult(
            path="a.html",
            screen="S-F1-01",
            state="ok",
            device="mobile",
            persona="U2",
            outcome=MockupOutcome.KEPT,
            message=" Unchanged. ",
        )
        assert (result.path, result.screen, result.state, result.device) == ("a.html", "S-F1-01", "ok", "mobile")
        assert result.persona == "U2"
        assert result.outcome is MockupOutcome.KEPT
        assert result.message == "Unchanged."

    def test_an_outcome_is_built_from_its_value(self) -> None:
        assert a_result(outcome="skeleton").outcome is MockupOutcome.SKELETON

    def test_none_becomes_the_default(self) -> None:
        result = a_result(persona=None, message=None)
        assert result.persona is None
        assert result.message is None

    def test_an_empty_message_becomes_none(self) -> None:
        assert a_result(message="   ").message is None

    @pytest.mark.parametrize("field", REQUIRED)
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidMockupResultException):
            a_result(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEMockupResultInvalidPath),
            ("path", "  ", SEMockupResultInvalidPath),
            ("path", 3, SEMockupResultInvalidPath),
            ("screen", "", SEMockupResultInvalidScreen),
            ("screen", 3, SEMockupResultInvalidScreen),
            ("state", "", SEMockupResultInvalidState),
            ("state", 3, SEMockupResultInvalidState),
            ("device", "", SEMockupResultInvalidDevice),
            ("device", 3, SEMockupResultInvalidDevice),
            ("persona", 3, SEMockupResultInvalidPersona),
            ("outcome", "lost", SEMockupResultInvalidOutcome),
            ("outcome", 3, SEMockupResultInvalidOutcome),
            ("outcome", "", SEMockupResultInvalidOutcome),
            ("message", 3, SEMockupResultInvalidMessage),
            ("message", ["a"], SEMockupResultInvalidMessage),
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
            SEMockupResultInvalidDevice,
            SEMockupResultInvalidMessage,
            SEMockupResultInvalidOutcome,
            SEMockupResultInvalidPath,
            SEMockupResultInvalidPersona,
            SEMockupResultInvalidScreen,
            SEMockupResultInvalidState,
        ):
            assert issubclass(exception, SEInvalidMockupResultException)
        assert issubclass(SEInvalidMockupResultException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        result = a_result()
        assert MockupResult.model_validate(result.model_dump()) == result
        assert MockupResult.model_validate_json(result.model_dump_json()) == result
