from __future__ import annotations

# Standard library imports
from typing import Dict, List, Tuple, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.spec.freshness.enums import FreshnessCheck, FreshnessProblem, FreshnessStatus
from hscaffold.model.module.spec.freshness.finding import exception as exception_package
from hscaffold.model.module.spec.freshness.finding.exception import (
    SEFreshnessFindingInvalidCheck,
    SEFreshnessFindingInvalidDevice,
    SEFreshnessFindingInvalidHint,
    SEFreshnessFindingInvalidMessage,
    SEFreshnessFindingInvalidPath,
    SEFreshnessFindingInvalidPersona,
    SEFreshnessFindingInvalidProblem,
    SEFreshnessFindingInvalidScreen,
    SEFreshnessFindingInvalidState,
    SEFreshnessFindingInvalidStatus,
    SEFreshnessFindingInvalidTheme,
    SEInvalidFreshnessFindingException,
)
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding

OPTIONAL_FIELDS: Tuple[str, ...] = ("screen", "state", "persona", "device", "theme", "path", "hint")

NOT_TEXT: List[JsonValue] = [True, False, 7, 1.5, ["empty"], {"name": "empty"}]

BAD_TEXTS: Dict[str, Tuple[Type[SEInvalidFreshnessFindingException], List[JsonValue]]] = {
    "status": (SEFreshnessFindingInvalidStatus, [None, "", "wait", "FAIL"]),
    "check": (SEFreshnessFindingInvalidCheck, [None, "", "mockup", "MANIFEST"]),
    "problem": (SEFreshnessFindingInvalidProblem, [None, "", "gone", "not_captured"]),
    "message": (SEFreshnessFindingInvalidMessage, [None, "", "   "]),
    "screen": (SEFreshnessFindingInvalidScreen, ["", "S-F0-01", "S-F6-1", "s-f6-01", "UC-F10-05", "S-F6-01 list"]),
    "state": (SEFreshnessFindingInvalidState, ["", "two words", "empty_state", "a/b"]),
    "persona": (SEFreshnessFindingInvalidPersona, ["", "U", "u05", "05", "U05a"]),
    "device": (SEFreshnessFindingInvalidDevice, ["", "small phone", "small_phone", "a.b"]),
    "theme": (SEFreshnessFindingInvalidTheme, ["", "very dark", "very_dark", "a.b"]),
    "path": (
        SEFreshnessFindingInvalidPath,
        [
            "",
            "   ",
            "/docs/mockups/a.html",
            "C:/mockups/a.html",
            "c:a.html",
            "docs\\mockups\\a.html",
            ".",
            "..",
            "./a.html",
            "../a.html",
            "docs/./a.html",
            "docs/../a.html",
        ],
    ),
    "hint": (SEFreshnessFindingInvalidHint, ["", "   "]),
}

BAD_VALUES: List[Tuple[str, JsonValue, Type[SEInvalidFreshnessFindingException]]] = [
    (field, bad, exception) for field, (exception, values) in BAD_TEXTS.items() for bad in values + NOT_TEXT
]


def a_finding(**changes: JsonValue) -> FreshnessFinding:
    data: Dict[str, JsonValue] = {
        "status": "fail",
        "check": "mock-up",
        "problem": "missing",
        "message": "The state has no mock-up.",
    }
    data.update(changes)
    return FreshnessFinding.model_validate(data)


def a_full_finding() -> FreshnessFinding:
    return FreshnessFinding(
        status=FreshnessStatus.NOTE,
        check=FreshnessCheck.SCREENSHOT,
        problem=FreshnessProblem.NOT_CAPTURED,
        message="The screenshot is not captured.",
        screen="S-F10-01",
        state="offline-first",
        persona="U05",
        device="mobile",
        theme="dark",
        path="docs/screenshots/s-f10-01/offline-first.png",
        hint="run: hscaffold spec gui screenshots --screen S-F10-01",
    )


class TestFreshnessFinding:
    def test_defaults(self) -> None:
        finding = a_finding()
        assert finding.status is FreshnessStatus.FAIL
        assert finding.check is FreshnessCheck.MOCKUP
        assert finding.problem is FreshnessProblem.MISSING
        assert finding.message == "The state has no mock-up."
        assert [getattr(finding, field) for field in OPTIONAL_FIELDS] == [None] * len(OPTIONAL_FIELDS)

    def test_full_valid_construction(self) -> None:
        finding = a_full_finding()
        assert finding.status is FreshnessStatus.NOTE
        assert finding.check is FreshnessCheck.SCREENSHOT
        assert finding.problem is FreshnessProblem.NOT_CAPTURED
        assert finding.message == "The screenshot is not captured."
        assert finding.screen == "S-F10-01"
        assert finding.state == "offline-first"
        assert finding.persona == "U05"
        assert finding.device == "mobile"
        assert finding.theme == "dark"
        assert finding.path == "docs/screenshots/s-f10-01/offline-first.png"
        assert finding.hint == "run: hscaffold spec gui screenshots --screen S-F10-01"

    def test_none_becomes_the_default(self) -> None:
        finding = a_finding(**{field: None for field in OPTIONAL_FIELDS})
        assert [getattr(finding, field) for field in OPTIONAL_FIELDS] == [None] * len(OPTIONAL_FIELDS)

    @pytest.mark.parametrize(("field", "bad", "exception"), BAD_VALUES)
    def test_rejects_bad_values(
        self, field: str, bad: JsonValue, exception: Type[SEInvalidFreshnessFindingException]
    ) -> None:
        with pytest.raises(exception):
            a_finding(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_finding(colour="red")

    def test_round_trip(self) -> None:
        finding = a_full_finding()
        assert FreshnessFinding.model_validate(finding.model_dump(mode="json")) == finding

    def test_the_json_dump_has_the_keys_of_the_report(self) -> None:
        dump = a_full_finding().model_dump(mode="json")
        assert sorted(dump) == sorted(("status", "check", "problem", "message", *OPTIONAL_FIELDS))
        assert (dump["screen"], dump["state"], dump["device"], dump["theme"]) == (
            "S-F10-01",
            "offline-first",
            "mobile",
            "dark",
        )
        assert (dump["status"], dump["check"], dump["problem"]) == ("note", "screenshot", "not-captured")
        assert dump["message"] == "The screenshot is not captured."

    def test_the_texts_are_stripped(self) -> None:
        finding = a_finding(message="  Gone.  ", screen="  S-F6-01  ", path="  docs/a.html  ", hint="  Run it.  ")
        assert (finding.message, finding.screen, finding.path, finding.hint) == (
            "Gone.",
            "S-F6-01",
            "docs/a.html",
            "Run it.",
        )

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_finding().message = "Other."

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception, _ in BAD_TEXTS.values():
            assert issubclass(exception, SEInvalidFreshnessFindingException)
        assert issubclass(SEInvalidFreshnessFindingException, SEInvalidModelException)

    def test_the_exception_package_exports_every_exception_sorted(self) -> None:
        names = [exception.__name__ for exception, _ in BAD_TEXTS.values()]
        assert exception_package.__all__ == sorted([*names, SEInvalidFreshnessFindingException.__name__])
