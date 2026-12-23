from __future__ import annotations

import json
import os
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.model.module.spec.screenshot.manifest.manifest import ScreenshotManifest
from hscaffold.module.spec.screenshot.exception import SESpecScreenshotManifestUnreadable, SESpecScreenshotUnwritable
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile


def an_entry(path: str) -> ScreenshotEntry:
    return ScreenshotEntry(
        path=path,
        screen="S-F6-01",
        state="default",
        device="desktop",
        theme="light",
        sources="sha256:" + "a" * 64,
        width_px=1440,
        height_px=900,
        digest="sha256:" + "b" * 64,
        browser="chromium 1.0",
        system="linux",
    )


def a_manifest(paths: List[str]) -> ScreenshotManifest:
    return ScreenshotManifest(entries=[an_entry(path) for path in paths])


class TestScreenshotManifestFile:
    def test_the_path_ends_in_gui_manifest_json(self, tmp_path: Path) -> None:
        assert ScreenshotManifestFile().path(tmp_path) == tmp_path / "gui-manifest.json"
        assert ScreenshotManifestFile.NAME == "gui-manifest.json"

    def test_reading_a_missing_file_gives_an_empty_manifest(self, tmp_path: Path) -> None:
        assert ScreenshotManifestFile().read(tmp_path / "gui-manifest.json") == ScreenshotManifest()

    def test_reading_bad_json_raises(self, tmp_path: Path) -> None:
        path = tmp_path / "gui-manifest.json"
        path.write_text("{not json", encoding="utf-8")
        with pytest.raises(SESpecScreenshotManifestUnreadable):
            ScreenshotManifestFile().read(path)

    @pytest.mark.parametrize("text", ['{"version": "x"}', '{"unknown": 1}', "[1, 2]"])
    def test_reading_an_invalid_manifest_raises(self, tmp_path: Path, text: str) -> None:
        path = tmp_path / "gui-manifest.json"
        path.write_text(text, encoding="utf-8")
        with pytest.raises(SESpecScreenshotManifestUnreadable):
            ScreenshotManifestFile().read(path)

    def test_a_written_manifest_is_read_back_equal(self, tmp_path: Path) -> None:
        files = ScreenshotManifestFile()
        path = files.path(tmp_path)
        manifest = a_manifest(["b.png", "a.png"])
        files.write(path, manifest)
        assert files.read(path) == files.read(path)
        assert [entry.path for entry in files.read(path).entries] == ["a.png", "b.png"]

    def test_render_sorts_the_entries_by_path(self) -> None:
        data = json.loads(ScreenshotManifestFile().render(a_manifest(["c.png", "a.png", "b.png"])))
        assert [entry["path"] for entry in data["entries"]] == ["a.png", "b.png", "c.png"]

    def test_render_sorts_kebab_case_keys_and_ends_in_a_newline(self) -> None:
        text = ScreenshotManifestFile().render(a_manifest(["a.png"]))
        data = json.loads(text)
        assert text.endswith("\n")
        assert not text.endswith("\n\n")
        assert list(data) == sorted(data)
        entry_keys = list(data["entries"][0])
        assert entry_keys == sorted(entry_keys)
        assert "width-px" in entry_keys
        assert all("_" not in key for key in entry_keys)

    def test_render_is_the_same_text_twice(self) -> None:
        files = ScreenshotManifestFile()
        manifest = a_manifest(["b.png", "a.png"])
        assert files.render(manifest) == files.render(manifest)

    def test_render_holds_no_date_and_no_host(self) -> None:
        text = ScreenshotManifestFile().render(a_manifest(["a.png"]))
        assert set(json.loads(text)["entries"][0]) == {
            "path",
            "screen",
            "state",
            "persona",
            "device",
            "theme",
            "sources",
            "width-px",
            "height-px",
            "digest",
            "browser",
            "system",
            "origin",
            "account",
            "route",
        }

    def test_a_mock_up_row_and_an_application_row_render_sorted_by_path_and_the_same_twice(self) -> None:
        files = ScreenshotManifestFile()
        application = ScreenshotEntry.model_validate(
            {
                **an_entry("a.png").model_dump(by_alias=True),
                "origin": "application",
                "account": "admin",
                "route": "/orders/new",
            }
        )
        manifest = ScreenshotManifest(entries=[an_entry("b.png"), application])
        text = files.render(manifest)
        rows = json.loads(text)["entries"]
        assert [(row["path"], row["origin"], row["account"], row["route"]) for row in rows] == [
            ("a.png", "application", "admin", "/orders/new"),
            ("b.png", "mock-up", None, None),
        ]
        assert files.render(manifest) == text
        assert files.render(ScreenshotManifest(entries=[application, an_entry("b.png")])) == text

    def test_write_writes_whole_and_returns_true(self, tmp_path: Path) -> None:
        files = ScreenshotManifestFile()
        path = files.path(tmp_path)
        manifest = a_manifest(["a.png"])
        assert files.write(path, manifest) is True
        assert path.read_text(encoding="utf-8") == files.render(manifest)
        assert [item.name for item in tmp_path.iterdir()] == ["gui-manifest.json"]

    def test_writing_the_same_manifest_again_returns_false_and_leaves_the_file_untouched(self, tmp_path: Path) -> None:
        files = ScreenshotManifestFile()
        path = files.path(tmp_path)
        manifest = a_manifest(["a.png"])
        files.write(path, manifest)
        os.utime(path, ns=(1_000_000_000, 1_000_000_000))
        before = path.stat().st_mtime_ns
        assert files.write(path, manifest) is False
        assert path.stat().st_mtime_ns == before

    def test_writing_another_manifest_replaces_the_file(self, tmp_path: Path) -> None:
        files = ScreenshotManifestFile()
        path = files.path(tmp_path)
        files.write(path, a_manifest(["a.png"]))
        assert files.write(path, a_manifest(["a.png", "b.png"])) is True
        assert len(files.read(path).entries) == 2

    def test_an_unwritable_folder_raises_and_leaves_nothing_behind(self, tmp_path: Path) -> None:
        blocker = tmp_path / "blocker"
        blocker.write_text("x", encoding="utf-8")
        with pytest.raises(SESpecScreenshotUnwritable):
            ScreenshotManifestFile().write(blocker / "gui-manifest.json", a_manifest(["a.png"]))
        assert [item.name for item in tmp_path.iterdir()] == ["blocker"]
        assert blocker.read_text(encoding="utf-8") == "x"
