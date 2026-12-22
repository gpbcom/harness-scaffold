from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.capability.exception import (
    SECaptureCapabilitiesInvalidEngines,
    SECaptureCapabilitiesInvalidFeatures,
    SECaptureCapabilitiesInvalidKinds,
    SECaptureCapabilitiesInvalidOrigins,
    SECaptureCapabilitiesInvalidVersionMajor,
    SECaptureCapabilitiesInvalidVersionMinor,
    SEInvalidCaptureCapabilitiesException,
)
from hscaffold.model.module.spec.capture.enums import CaptureFeature, CaptureOrigin

VALID: Dict[str, JsonValue] = {
    "version_major": 1,
    "version_minor": 2,
    "kinds": ["web", "mobile"],
    "engines": ["browser"],
    "origins": ["mock-up", "application"],
    "features": ["full-page"],
}

REQUIRED = ["version_major", "version_minor", "kinds", "engines", "origins"]


def capabilities(**changes: JsonValue) -> CaptureCapabilities:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return CaptureCapabilities.model_validate(data)


class TestCaptureCapabilities:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "features"}
        assert CaptureCapabilities.model_validate(values).features == []

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            CaptureCapabilities.model_validate(values)

    def test_full_valid_construction(self) -> None:
        result = capabilities()
        assert (result.version_major, result.version_minor) == (1, 2)
        assert result.kinds == [InterfaceKind.WEB, InterfaceKind.MOBILE]
        assert result.engines == [InterfaceEngine.BROWSER]
        assert result.origins == [CaptureOrigin.MOCK_UP, CaptureOrigin.APPLICATION]
        assert result.features == [CaptureFeature.FULL_PAGE]

    def test_none_becomes_the_default(self) -> None:
        assert capabilities(features=None).features == []

    @pytest.mark.parametrize("field", REQUIRED)
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidCaptureCapabilitiesException):
            capabilities(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("version_major", 0, SECaptureCapabilitiesInvalidVersionMajor),
            ("version_major", True, SECaptureCapabilitiesInvalidVersionMajor),
            ("version_major", "1", SECaptureCapabilitiesInvalidVersionMajor),
            ("version_minor", -1, SECaptureCapabilitiesInvalidVersionMinor),
            ("version_minor", False, SECaptureCapabilitiesInvalidVersionMinor),
            ("version_minor", "0", SECaptureCapabilitiesInvalidVersionMinor),
            ("kinds", [], SECaptureCapabilitiesInvalidKinds),
            ("kinds", ["web", "web"], SECaptureCapabilitiesInvalidKinds),
            ("kinds", ["tv"], SECaptureCapabilitiesInvalidKinds),
            ("kinds", "web", SECaptureCapabilitiesInvalidKinds),
            ("engines", [], SECaptureCapabilitiesInvalidEngines),
            ("engines", ["browser", "browser"], SECaptureCapabilitiesInvalidEngines),
            ("engines", ["quantum"], SECaptureCapabilitiesInvalidEngines),
            ("origins", [], SECaptureCapabilitiesInvalidOrigins),
            ("origins", ["mock-up", "mock-up"], SECaptureCapabilitiesInvalidOrigins),
            ("origins", ["cloud"], SECaptureCapabilitiesInvalidOrigins),
            ("features", ["gestures", "gestures"], SECaptureCapabilitiesInvalidFeatures),
            ("features", ["video"], SECaptureCapabilitiesInvalidFeatures),
            ("features", 3, SECaptureCapabilitiesInvalidFeatures),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            capabilities(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            capabilities(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            capabilities().version_major = 2

    @pytest.mark.parametrize(
        ("kind", "engine", "origin", "expected"),
        [
            (InterfaceKind.WEB, InterfaceEngine.BROWSER, CaptureOrigin.MOCK_UP, True),
            (InterfaceKind.MOBILE, InterfaceEngine.BROWSER, CaptureOrigin.APPLICATION, True),
            (InterfaceKind.DESKTOP, InterfaceEngine.BROWSER, CaptureOrigin.MOCK_UP, False),
            (InterfaceKind.WEB, InterfaceEngine.TAURI, CaptureOrigin.MOCK_UP, False),
        ],
    )
    def test_fits_is_true_only_when_kind_engine_and_origin_are_listed(
        self, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin, expected: bool
    ) -> None:
        assert capabilities().fits(kind, engine, origin) is expected

    def test_fits_is_false_when_the_origin_is_not_listed(self) -> None:
        result = capabilities(origins=["mock-up"])
        assert result.fits(InterfaceKind.WEB, InterfaceEngine.BROWSER, CaptureOrigin.APPLICATION) is False

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SECaptureCapabilitiesInvalidEngines,
            SECaptureCapabilitiesInvalidFeatures,
            SECaptureCapabilitiesInvalidKinds,
            SECaptureCapabilitiesInvalidOrigins,
            SECaptureCapabilitiesInvalidVersionMajor,
            SECaptureCapabilitiesInvalidVersionMinor,
        ):
            assert issubclass(exception, SEInvalidCaptureCapabilitiesException)
        assert issubclass(SEInvalidCaptureCapabilitiesException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        result = capabilities()
        dumped = result.model_dump(by_alias=True)
        assert "version-major" in dumped
        assert CaptureCapabilities.model_validate(dumped) == result
        assert CaptureCapabilities.model_validate_json(result.model_dump_json(by_alias=True)) == result
