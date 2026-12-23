from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.model.module.spec.screenshot.manifest.entry.exception import (
    SEInvalidScreenshotEntryException,
    SEScreenshotEntryInvalidAccount,
    SEScreenshotEntryInvalidBrowser,
    SEScreenshotEntryInvalidDevice,
    SEScreenshotEntryInvalidDigest,
    SEScreenshotEntryInvalidHeightPx,
    SEScreenshotEntryInvalidOrigin,
    SEScreenshotEntryInvalidPath,
    SEScreenshotEntryInvalidPersona,
    SEScreenshotEntryInvalidRoute,
    SEScreenshotEntryInvalidScreen,
    SEScreenshotEntryInvalidSources,
    SEScreenshotEntryInvalidState,
    SEScreenshotEntryInvalidSystem,
    SEScreenshotEntryInvalidTheme,
    SEScreenshotEntryInvalidWidthPx,
)

DIGEST = "sha256:" + "a1" * 32
OTHER = "sha256:" + "b2" * 32

VALID: Dict[str, JsonValue] = {
    "path": "shots/s-f6-01-empty-desktop-dark.png",
    "screen": "S-F6-01",
    "state": "empty",
    "persona": "U1",
    "device": "desktop",
    "theme": "dark",
    "sources": DIGEST,
    "width_px": 1440,
    "height_px": 900,
    "digest": OTHER,
    "browser": "chromium 131.0",
    "system": "linux x86_64",
}

REQUIRED = [
    "path",
    "screen",
    "state",
    "device",
    "theme",
    "sources",
    "width_px",
    "height_px",
    "digest",
    "browser",
    "system",
]


def an_entry(**changes: JsonValue) -> ScreenshotEntry:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return ScreenshotEntry.model_validate(data)


class TestScreenshotEntry:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "persona"}
        entry = ScreenshotEntry.model_validate(values)
        assert entry.persona is None
        assert entry.origin is CaptureOrigin.MOCK_UP
        assert (entry.account, entry.route) == (None, None)

    @pytest.mark.parametrize("field", REQUIRED)
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            ScreenshotEntry.model_validate(values)

    def test_the_bounds_and_patterns_are_pinned(self) -> None:
        assert ScreenshotEntry.WIDTH_PX_MIN == 1
        assert ScreenshotEntry.HEIGHT_PX_MIN == 1
        assert ScreenshotEntry.SOURCES_PATTERN == r"^sha256:[0-9a-f]{64}$"
        assert ScreenshotEntry.DIGEST_PATTERN == r"^sha256:[0-9a-f]{64}$"

    def test_full_valid_construction(self) -> None:
        entry = ScreenshotEntry(
            path="a/b.png",
            screen="S-F10-03",
            state="loaded",
            persona="U12",
            device="mobile",
            theme="light",
            sources=DIGEST,
            width_px=390,
            height_px=844,
            digest=OTHER,
            browser=" chromium 131.0 ",
            system="linux",
        )
        assert (entry.path, entry.screen, entry.state, entry.persona) == ("a/b.png", "S-F10-03", "loaded", "U12")
        assert (entry.device, entry.theme, entry.sources) == ("mobile", "light", DIGEST)
        assert (entry.width_px, entry.height_px, entry.digest) == (390, 844, OTHER)
        assert (entry.browser, entry.system) == ("chromium 131.0", "linux")

    def test_none_becomes_the_default(self) -> None:
        entry = an_entry(persona=None, origin=None, account=None, route=None)
        assert entry.persona is None
        assert entry.origin is CaptureOrigin.MOCK_UP
        assert (entry.account, entry.route) == (None, None)

    @pytest.mark.parametrize(
        ("given", "origin"),
        [
            (CaptureOrigin.MOCK_UP, CaptureOrigin.MOCK_UP),
            ("mock-up", CaptureOrigin.MOCK_UP),
            (CaptureOrigin.APPLICATION, CaptureOrigin.APPLICATION),
            ("application", CaptureOrigin.APPLICATION),
        ],
    )
    def test_an_origin_is_the_enum_or_its_value(self, given: str, origin: CaptureOrigin) -> None:
        assert an_entry(origin=given).origin is origin

    def test_an_application_entry_holds_its_account_and_route_stripped(self) -> None:
        entry = an_entry(origin="application", account=" admin ", route=" /orders/new ")
        assert (entry.account, entry.route) == ("admin", "/orders/new")

    def test_an_application_entry_needs_no_account_and_no_route(self) -> None:
        entry = an_entry(origin="application")
        assert (entry.account, entry.route) == (None, None)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("account", "", SEScreenshotEntryInvalidAccount),
            ("account", "   ", SEScreenshotEntryInvalidAccount),
            ("account", 3, SEScreenshotEntryInvalidAccount),
            ("route", "", SEScreenshotEntryInvalidRoute),
            ("route", "   ", SEScreenshotEntryInvalidRoute),
            ("route", 3, SEScreenshotEntryInvalidRoute),
            ("route", "orders/new", SEScreenshotEntryInvalidRoute),
        ],
    )
    def test_an_application_entry_rejects_a_bad_account_or_route(
        self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception):
            an_entry(origin="application", **{field: bad})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("account", "admin", SEScreenshotEntryInvalidAccount),
            ("route", "/orders/new", SEScreenshotEntryInvalidRoute),
        ],
    )
    @pytest.mark.parametrize("origin", [None, "mock-up"])
    def test_a_mock_up_entry_has_no_account_and_no_route(
        self, origin: JsonValue, field: str, value: str, exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception):
            an_entry(origin=origin, **{field: value})

    @pytest.mark.parametrize("field", REQUIRED)
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidScreenshotEntryException):
            an_entry(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("path", "", SEScreenshotEntryInvalidPath),
            ("path", 3, SEScreenshotEntryInvalidPath),
            ("screen", "", SEScreenshotEntryInvalidScreen),
            ("screen", 3, SEScreenshotEntryInvalidScreen),
            ("state", "", SEScreenshotEntryInvalidState),
            ("state", 3, SEScreenshotEntryInvalidState),
            ("persona", "", SEScreenshotEntryInvalidPersona),
            ("persona", 3, SEScreenshotEntryInvalidPersona),
            ("device", "", SEScreenshotEntryInvalidDevice),
            ("device", 3, SEScreenshotEntryInvalidDevice),
            ("theme", "", SEScreenshotEntryInvalidTheme),
            ("theme", 3, SEScreenshotEntryInvalidTheme),
            ("sources", "", SEScreenshotEntryInvalidSources),
            ("sources", 3, SEScreenshotEntryInvalidSources),
            ("sources", "sha256:abc", SEScreenshotEntryInvalidSources),
            ("sources", "md5:" + "a" * 64, SEScreenshotEntryInvalidSources),
            ("sources", "sha256:" + "A" * 64, SEScreenshotEntryInvalidSources),
            ("digest", "", SEScreenshotEntryInvalidDigest),
            ("digest", 3, SEScreenshotEntryInvalidDigest),
            ("digest", "sha256:abc", SEScreenshotEntryInvalidDigest),
            ("digest", "md5:" + "a" * 64, SEScreenshotEntryInvalidDigest),
            ("digest", "sha256:" + "A" * 64, SEScreenshotEntryInvalidDigest),
            ("width_px", 0, SEScreenshotEntryInvalidWidthPx),
            ("width_px", -5, SEScreenshotEntryInvalidWidthPx),
            ("width_px", True, SEScreenshotEntryInvalidWidthPx),
            ("width_px", "wide", SEScreenshotEntryInvalidWidthPx),
            ("height_px", 0, SEScreenshotEntryInvalidHeightPx),
            ("height_px", -5, SEScreenshotEntryInvalidHeightPx),
            ("height_px", True, SEScreenshotEntryInvalidHeightPx),
            ("height_px", "tall", SEScreenshotEntryInvalidHeightPx),
            ("browser", "", SEScreenshotEntryInvalidBrowser),
            ("browser", "   ", SEScreenshotEntryInvalidBrowser),
            ("browser", 3, SEScreenshotEntryInvalidBrowser),
            ("system", "", SEScreenshotEntryInvalidSystem),
            ("system", "   ", SEScreenshotEntryInvalidSystem),
            ("system", 3, SEScreenshotEntryInvalidSystem),
            ("origin", "", SEScreenshotEntryInvalidOrigin),
            ("origin", "figma", SEScreenshotEntryInvalidOrigin),
            ("origin", "mock_up", SEScreenshotEntryInvalidOrigin),
            ("origin", 3, SEScreenshotEntryInvalidOrigin),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_entry(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_entry(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_entry().theme = "light"

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEScreenshotEntryInvalidAccount,
            SEScreenshotEntryInvalidBrowser,
            SEScreenshotEntryInvalidDevice,
            SEScreenshotEntryInvalidDigest,
            SEScreenshotEntryInvalidHeightPx,
            SEScreenshotEntryInvalidOrigin,
            SEScreenshotEntryInvalidPath,
            SEScreenshotEntryInvalidPersona,
            SEScreenshotEntryInvalidRoute,
            SEScreenshotEntryInvalidScreen,
            SEScreenshotEntryInvalidSources,
            SEScreenshotEntryInvalidState,
            SEScreenshotEntryInvalidSystem,
            SEScreenshotEntryInvalidTheme,
            SEScreenshotEntryInvalidWidthPx,
        ):
            assert issubclass(exception, SEInvalidScreenshotEntryException)
        assert issubclass(SEInvalidScreenshotEntryException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        entry = an_entry()
        assert ScreenshotEntry.model_validate(entry.model_dump()) == entry
        assert ScreenshotEntry.model_validate_json(entry.model_dump_json()) == entry

    def test_an_application_entry_round_trips_with_its_origin_account_and_route(self) -> None:
        entry = an_entry(origin="application", account="admin", route="/orders/new")
        dumped = entry.model_dump(mode="json", by_alias=True)
        assert (dumped["origin"], dumped["account"], dumped["route"]) == ("application", "admin", "/orders/new")
        assert ScreenshotEntry.model_validate(dumped) == entry
        assert ScreenshotEntry.model_validate_json(entry.model_dump_json(by_alias=True)) == entry

    def test_the_aliases_are_kebab_case(self) -> None:
        dumped = an_entry().model_dump(by_alias=True)
        assert dumped["width-px"] == 1440
        assert dumped["height-px"] == 900
        assert "width_px" not in dumped
        assert ScreenshotEntry.model_validate(dumped) == an_entry()
