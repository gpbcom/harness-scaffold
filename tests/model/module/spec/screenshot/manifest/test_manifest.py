from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.model.module.spec.screenshot.manifest.exception import (
    SEInvalidScreenshotManifestException,
    SEScreenshotManifestInvalidEntries,
    SEScreenshotManifestInvalidVersion,
)
from hscaffold.model.module.spec.screenshot.manifest.manifest import ScreenshotManifest

DIGEST = "sha256:" + "a1" * 32


def an_entry(path: str, digest: str = DIGEST) -> ScreenshotEntry:
    values: Dict[str, JsonValue] = {
        "path": path,
        "screen": "S-F6-01",
        "state": "empty",
        "device": "desktop",
        "theme": "dark",
        "sources": DIGEST,
        "width_px": 1440,
        "height_px": 900,
        "digest": digest,
        "browser": "chromium 131.0",
        "system": "linux x86_64",
    }
    return ScreenshotEntry.model_validate(values)


def paths(manifest: ScreenshotManifest) -> List[str]:
    return [entry.path for entry in manifest.entries]


class TestScreenshotManifest:
    def test_defaults(self) -> None:
        manifest = ScreenshotManifest()
        assert manifest.version == 1
        assert manifest.entries == []

    def test_the_minimum_version_is_pinned(self) -> None:
        assert ScreenshotManifest.VERSION_MIN == 1

    def test_full_valid_construction(self) -> None:
        manifest = ScreenshotManifest(version=2, entries=[an_entry("b.png"), an_entry("a.png")])
        assert manifest.version == 2
        assert paths(manifest) == ["a.png", "b.png"]

    def test_none_becomes_the_default(self) -> None:
        manifest = ScreenshotManifest.model_validate({"version": None, "entries": None})
        assert manifest.version == 1
        assert manifest.entries == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("version", 0, SEScreenshotManifestInvalidVersion),
            ("version", -1, SEScreenshotManifestInvalidVersion),
            ("version", True, SEScreenshotManifestInvalidVersion),
            ("version", "one", SEScreenshotManifestInvalidVersion),
            ("entries", "none", SEScreenshotManifestInvalidEntries),
            ("entries", 3, SEScreenshotManifestInvalidEntries),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ScreenshotManifest.model_validate({field: bad})

    def test_two_entries_with_the_same_path_are_refused(self) -> None:
        with pytest.raises(SEScreenshotManifestInvalidEntries):
            ScreenshotManifest(entries=[an_entry("a.png"), an_entry("a.png")])

    def test_the_entries_are_kept_sorted_by_path(self) -> None:
        manifest = ScreenshotManifest(entries=[an_entry("c.png"), an_entry("a.png"), an_entry("b.png")])
        assert paths(manifest) == ["a.png", "b.png", "c.png"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ScreenshotManifest.model_validate({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            ScreenshotManifest().version = 2

    def test_an_entry_is_found_by_its_path(self) -> None:
        manifest = ScreenshotManifest(entries=[an_entry("a.png"), an_entry("b.png")])
        found = manifest.entry("b.png")
        assert found is not None
        assert found.path == "b.png"

    def test_an_unknown_path_finds_none(self) -> None:
        assert ScreenshotManifest(entries=[an_entry("a.png")]).entry("z.png") is None

    def test_with_entries_replaces_the_same_path_and_adds_the_new_ones_sorted(self) -> None:
        other = "sha256:" + "c3" * 32
        manifest = ScreenshotManifest(entries=[an_entry("b.png"), an_entry("d.png")])
        updated = manifest.with_entries([an_entry("d.png", other), an_entry("a.png")])
        assert paths(updated) == ["a.png", "b.png", "d.png"]
        replaced = updated.entry("d.png")
        assert replaced is not None
        assert replaced.digest == other

    def test_with_entries_leaves_the_original_unchanged(self) -> None:
        manifest = ScreenshotManifest(entries=[an_entry("b.png")])
        updated = manifest.with_entries([an_entry("a.png")])
        assert paths(manifest) == ["b.png"]
        assert updated is not manifest

    def test_with_no_entries_keeps_the_same_content(self) -> None:
        manifest = ScreenshotManifest(entries=[an_entry("a.png")])
        assert manifest.with_entries([]) == manifest

    def test_with_entries_keeps_the_version(self) -> None:
        assert ScreenshotManifest(version=3).with_entries([an_entry("a.png")]).version == 3

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (SEScreenshotManifestInvalidEntries, SEScreenshotManifestInvalidVersion):
            assert issubclass(exception, SEInvalidScreenshotManifestException)
        assert issubclass(SEInvalidScreenshotManifestException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        manifest = ScreenshotManifest(entries=[an_entry("b.png"), an_entry("a.png")])
        assert ScreenshotManifest.model_validate(manifest.model_dump()) == manifest
        assert ScreenshotManifest.model_validate_json(manifest.model_dump_json()) == manifest

    def test_the_round_trip_by_alias_keeps_the_kebab_case_keys(self) -> None:
        manifest = ScreenshotManifest(entries=[an_entry("a.png")])
        dumped = manifest.model_dump(by_alias=True)
        assert dumped["entries"][0]["width-px"] == 1440
        assert ScreenshotManifest.model_validate(dumped) == manifest
