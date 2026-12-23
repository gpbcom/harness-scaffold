from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.module.adoption.screen.exception import SEScreenInventoryUnwritableError
from hscaffold.module.adoption.screen.inventory.inventory import ScreenInventoryFile

FOLDER = "docs/harness/retro-specs"
PAST_NS = 1_000_000_000_000_000_000


def a_screen(route: str, origin: str = "route") -> Dict[str, JsonValue]:
    screen: Dict[str, JsonValue] = {"interface": "backoffice", "kind": "web", "route": route, "origin": origin}
    if origin == "route":
        screen.update({"file": "src/web/pages.py", "line": 3, "pack": "python"})
    return screen


def an_inventory(*routes: str) -> ScreenInventory:
    screens = [a_screen("/linked", "link"), *[a_screen(route) for route in routes or ("/b", "/a")]]
    return ScreenInventory.model_validate(
        {
            "screens": screens,
            "misses": [{"interface": "backoffice", "route": "/c", "cause": "No answer."}],
            "not-captured": ["kiosk"],
        }
    )


def a_file(root: Path) -> ScreenInventoryFile:
    return ScreenInventoryFile(root, FOLDER)


class TestScreenInventoryFile:
    def test_the_path_is_the_inventory_name_below_the_retro_folder(self, tmp_path: Path) -> None:
        assert ScreenInventoryFile.NAME == "screen-inventory.json"
        assert a_file(tmp_path).path == tmp_path / FOLDER / "screen-inventory.json"

    def test_write_creates_the_folder_and_the_file(self, tmp_path: Path) -> None:
        assert a_file(tmp_path).write(an_inventory()) is True
        assert (tmp_path / FOLDER / "screen-inventory.json").is_file()

    def test_the_file_has_line_feed_ends_two_space_indent_and_a_final_newline(self, tmp_path: Path) -> None:
        inventory_file = a_file(tmp_path)
        inventory_file.write(an_inventory())
        data = inventory_file.path.read_bytes()
        assert data.startswith(b'{\n  "')
        assert data.endswith(b"}\n")
        assert b"\r" not in data

    def test_the_keys_are_kebab_case_and_sorted_and_the_screens_ordered(self, tmp_path: Path) -> None:
        inventory_file = a_file(tmp_path)
        inventory_file.write(an_inventory())
        seen: List[List[str]] = []

        def record(pairs: List[Tuple[str, JsonValue]]) -> Dict[str, JsonValue]:
            seen.append([key for key, _ in pairs])
            return dict(pairs)

        content = json.loads(inventory_file.path.read_text(encoding="utf-8"), object_pairs_hook=record)
        assert all(keys == sorted(keys) for keys in seen)
        assert content["not-captured"] == ["kiosk"]
        assert not any("_" in key for keys in seen for key in keys)
        assert [screen["route"] for screen in content["screens"]] == ["/a", "/b", "/linked"]

    @pytest.mark.parametrize("routes", [("/b", "/a"), ("/a", "/b")])
    def test_a_second_write_of_the_same_inventory_leaves_the_file_untouched(
        self, tmp_path: Path, routes: Tuple[str, str]
    ) -> None:
        inventory_file = a_file(tmp_path)
        inventory_file.write(an_inventory("/b", "/a"))
        before = inventory_file.path.read_bytes()
        os.utime(inventory_file.path, ns=(PAST_NS, PAST_NS))
        assert inventory_file.write(an_inventory(*routes)) is False
        assert inventory_file.path.read_bytes() == before
        assert inventory_file.path.stat().st_mtime_ns == PAST_NS

    def test_a_changed_inventory_is_written(self, tmp_path: Path) -> None:
        inventory_file = a_file(tmp_path)
        inventory_file.write(an_inventory("/a"))
        assert inventory_file.write(an_inventory("/a", "/new")) is True
        assert "/new" in inventory_file.path.read_text(encoding="utf-8")

    def test_read_gives_back_the_ordered_inventory(self, tmp_path: Path) -> None:
        inventory_file = a_file(tmp_path)
        inventory_file.write(an_inventory())
        assert inventory_file.read() == an_inventory().ordered()

    def test_read_gives_none_when_the_file_is_absent(self, tmp_path: Path) -> None:
        assert a_file(tmp_path).read() is None

    @pytest.mark.parametrize("data", [b"{not json", b"", b"\xff\xfe"])
    def test_an_unparsable_file_is_refused(self, tmp_path: Path, data: bytes) -> None:
        inventory_file = a_file(tmp_path)
        inventory_file.path.parent.mkdir(parents=True)
        inventory_file.path.write_bytes(data)
        with pytest.raises(SEScreenInventoryUnwritableError):
            inventory_file.read()

    def test_a_folder_that_cannot_be_created_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "docs").write_text("a file, not a folder\n", encoding="utf-8")
        with pytest.raises(SEScreenInventoryUnwritableError):
            a_file(tmp_path).write(an_inventory())
