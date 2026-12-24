from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.model.module.spec.screenshot.manifest.manifest import ScreenshotManifest
from hscaffold.module.adoption.capture.source.source import CaptureSource
from hscaffold.module.adoption.screen.inventory.inventory import ScreenInventoryFile
from hscaffold.module.adoption.screen.spec.exception import SEDrawingInputMissingError
from hscaffold.module.adoption.screen.spec.source.source import DrawingSource
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile
from tests.module.adoption.screen.step.helpers import RETRO, a_harness


class TestDrawingSource:
    @staticmethod
    def _gui(**sections: JsonValue) -> Dict[str, JsonValue]:
        return {"interfaces": [{"name": "shop", "kind": "web"}], **sections}

    @staticmethod
    def _screen(route: str) -> FoundScreen:
        return FoundScreen.model_validate(
            {"interface": "shop", "kind": "web", "route": route, "origin": "link", "states": ["normal"]}
        )

    @staticmethod
    def _entry(path: str, route: Optional[str]) -> ScreenshotEntry:
        return ScreenshotEntry.model_validate(
            {
                "path": path,
                "screen": "S-F1-01",
                "state": "normal",
                "device": "desktop",
                "theme": "light",
                "sources": f"sha256:{'a' * 64}",
                "width-px": 1280,
                "height-px": 720,
                "digest": f"sha256:{'b' * 64}",
                "browser": "chromium",
                "system": "linux",
                "origin": "application",
                "route": route,
            }
        )

    @staticmethod
    def _manifest(root: Path, folder: str, entries: List[ScreenshotEntry]) -> None:
        file = ScreenshotManifestFile()
        file.write(file.path(root / folder), ScreenshotManifest(entries=entries))

    def test_the_source_is_a_capture_source_of_the_validated_configuration(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())
        source = DrawingSource(tmp_path)

        assert isinstance(source, CaptureSource)
        assert source.config().project.name == "acme-shop"
        assert source.interfaces() == [InterfaceConfig.model_validate({"name": "shop", "kind": "web"})]

    def test_a_project_without_a_graphical_interface_has_no_interface(self, tmp_path: Path) -> None:
        a_harness(tmp_path, None)

        assert DrawingSource(tmp_path).interfaces() == []

    def test_the_specifications_folder_is_the_default_one_in_posix_form(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())

        assert DrawingSource(tmp_path).specs_folder() == "docs/specs"

    def test_the_retro_folder_is_the_written_one_in_posix_form(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())

        assert DrawingSource(tmp_path).retro_folder() == RETRO

    def test_the_inventory_written_by_the_screen_step_is_read(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())
        inventory = ScreenInventory(screens=[self._screen("/orders")])
        ScreenInventoryFile(tmp_path, RETRO).write(inventory)

        assert DrawingSource(tmp_path).inventory() == inventory

    def test_a_missing_inventory_names_the_step_that_finds_the_screens(self, tmp_path: Path) -> None:
        a_harness(tmp_path, self._gui())

        with pytest.raises(SEDrawingInputMissingError) as raised:
            DrawingSource(tmp_path).inventory()

        assert "hscaffold adopt" in raised.value.action

    @pytest.mark.parametrize("folder", [None, "shots/of-the-shop"], ids=["default", "written"])
    def test_the_entries_of_the_manifest_in_the_screenshots_folder_are_read(
        self, tmp_path: Path, folder: Optional[str]
    ) -> None:
        sections: Dict[str, JsonValue] = {} if folder is None else {"screenshots": {"folder": folder}}
        a_harness(tmp_path, self._gui(**sections))
        entries = [self._entry("orders/a.png", "/orders"), self._entry("users/a.png", "/users")]
        self._manifest(tmp_path, folder or "docs/specs/04-ux/screenshots", entries)

        assert DrawingSource(tmp_path).manifest_entries() == entries

    @pytest.mark.parametrize("entries", [None, []], ids=["missing", "empty"])
    def test_a_manifest_without_screenshots_names_the_capture_step(
        self, tmp_path: Path, entries: Optional[List[ScreenshotEntry]]
    ) -> None:
        a_harness(tmp_path, self._gui())
        if entries is not None:
            self._manifest(tmp_path, "docs/specs/04-ux/screenshots", entries)

        with pytest.raises(SEDrawingInputMissingError) as raised:
            DrawingSource(tmp_path).manifest_entries()

        assert "capture" in raised.value.action.lower()

    def test_the_entries_of_a_screen_are_those_of_its_route_sorted_by_path(self, tmp_path: Path) -> None:
        last = self._entry("orders/z.png", "/orders")
        first = self._entry("orders/a.png", "/orders")
        others = [
            self._entry("users/a.png", "/users"),
            self._entry("orders/new.png", "/orders/new"),
            self._entry("none.png", None),
        ]

        entries = DrawingSource(tmp_path).entries_of(self._screen("/orders"), [last, *others, first])

        assert entries == [first, last]
