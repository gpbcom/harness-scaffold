from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.capture.result.exception import (
    SECaptureResultInvalidBlockedRequests,
    SECaptureResultInvalidBrowser,
    SECaptureResultInvalidDigest,
    SECaptureResultInvalidDurationMs,
    SECaptureResultInvalidHeightPx,
    SECaptureResultInvalidOutput,
    SECaptureResultInvalidSystem,
    SECaptureResultInvalidWarnings,
    SECaptureResultInvalidWidthPx,
    SEInvalidCaptureResultException,
)
from hscaffold.model.module.spec.capture.result.result import CaptureResult

DIGEST = "sha256:" + "ab12" * 16

VALID: Dict[str, JsonValue] = {
    "output": "shots/s-f6-01.png",
    "width_px": 390,
    "height_px": 844,
    "digest": DIGEST,
    "browser": "chromium 131.0",
    "system": "linux",
    "duration_ms": 420,
    "blocked_requests": ["https://example.com/track.js"],
    "warnings": ["no visible theme difference"],
}

REQUIRED = ["output", "width_px", "height_px", "digest", "browser", "system", "duration_ms"]


def a_result(**changes: JsonValue) -> CaptureResult:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return CaptureResult.model_validate(data)


class TestCaptureResult:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key not in ("blocked_requests", "warnings")}
        result = CaptureResult.model_validate(values)
        assert result.blocked_requests == []
        assert result.warnings == []

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            CaptureResult.model_validate(values)

    def test_full_valid_construction(self) -> None:
        result = a_result(output=" a.png ")
        assert result.output == "a.png"
        assert (result.width_px, result.height_px) == (390, 844)
        assert result.digest == DIGEST
        assert (result.browser, result.system) == ("chromium 131.0", "linux")
        assert result.duration_ms == 420
        assert result.blocked_requests == ["https://example.com/track.js"]
        assert result.warnings == ["no visible theme difference"]

    def test_a_zero_duration_is_accepted(self) -> None:
        assert a_result(duration_ms=0).duration_ms == 0

    def test_none_becomes_the_default(self) -> None:
        result = a_result(blocked_requests=None, warnings=None)
        assert result.blocked_requests == []
        assert result.warnings == []

    @pytest.mark.parametrize("field", REQUIRED)
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidCaptureResultException):
            a_result(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("output", "", SECaptureResultInvalidOutput),
            ("output", 3, SECaptureResultInvalidOutput),
            ("width_px", 0, SECaptureResultInvalidWidthPx),
            ("width_px", True, SECaptureResultInvalidWidthPx),
            ("width_px", "390", SECaptureResultInvalidWidthPx),
            ("height_px", 0, SECaptureResultInvalidHeightPx),
            ("height_px", True, SECaptureResultInvalidHeightPx),
            ("digest", "", SECaptureResultInvalidDigest),
            ("digest", "ab12" * 16, SECaptureResultInvalidDigest),
            ("digest", "sha1:" + "ab" * 20, SECaptureResultInvalidDigest),
            ("digest", "sha256:" + "AB12" * 16, SECaptureResultInvalidDigest),
            ("digest", "sha256:" + "ab12" * 15, SECaptureResultInvalidDigest),
            ("digest", "sha256:" + "zz12" * 16, SECaptureResultInvalidDigest),
            ("digest", 3, SECaptureResultInvalidDigest),
            ("browser", "", SECaptureResultInvalidBrowser),
            ("browser", 3, SECaptureResultInvalidBrowser),
            ("system", "  ", SECaptureResultInvalidSystem),
            ("system", 3, SECaptureResultInvalidSystem),
            ("duration_ms", -1, SECaptureResultInvalidDurationMs),
            ("duration_ms", False, SECaptureResultInvalidDurationMs),
            ("duration_ms", "1", SECaptureResultInvalidDurationMs),
            ("blocked_requests", "a", SECaptureResultInvalidBlockedRequests),
            ("blocked_requests", [3], SECaptureResultInvalidBlockedRequests),
            ("blocked_requests", [""], SECaptureResultInvalidBlockedRequests),
            ("warnings", "a", SECaptureResultInvalidWarnings),
            ("warnings", [3], SECaptureResultInvalidWarnings),
            ("warnings", [""], SECaptureResultInvalidWarnings),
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
            a_result().system = "macos"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SECaptureResultInvalidBlockedRequests,
            SECaptureResultInvalidBrowser,
            SECaptureResultInvalidDigest,
            SECaptureResultInvalidDurationMs,
            SECaptureResultInvalidHeightPx,
            SECaptureResultInvalidOutput,
            SECaptureResultInvalidSystem,
            SECaptureResultInvalidWarnings,
            SECaptureResultInvalidWidthPx,
        ):
            assert issubclass(exception, SEInvalidCaptureResultException)
        assert issubclass(SEInvalidCaptureResultException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        result = a_result()
        dumped = result.model_dump(by_alias=True)
        assert "width-px" in dumped
        assert "blocked-requests" in dumped
        assert CaptureResult.model_validate(dumped) == result
        assert CaptureResult.model_validate_json(result.model_dump_json(by_alias=True)) == result
