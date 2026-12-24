from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from pydantic import JsonValue

from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.module.adoption.screen.coverage.coverage import ScreenCoverage
from hscaffold.module.spec.coverage.file.file import SpecCoverageFile

FOLDER = "docs/harness/retro-specs"


def an_interface(name: str, owner: Optional[str] = None) -> InterfaceConfig:
    section: Dict[str, JsonValue] = {"name": name, "kind": "web"}
    if owner is not None:
        section["screens-owner"] = owner
    return InterfaceConfig.model_validate(section)


def a_route(interface: str, route: str, file: str, line: int) -> Dict[str, JsonValue]:
    return {
        "interface": interface,
        "kind": "web",
        "route": route,
        "origin": "route",
        "file": file,
        "line": line,
        "pack": "python",
    }


def a_link(interface: str, route: str) -> Dict[str, JsonValue]:
    return {"interface": interface, "kind": "web", "route": route, "origin": "link"}


def an_inventory(*screens: Dict[str, JsonValue]) -> ScreenInventory:
    return ScreenInventory.model_validate({"screens": list(screens)})


def two_owners() -> ScreenInventory:
    return an_inventory(
        a_route("backoffice", "/a", "src/z.py", 1),
        a_route("backoffice", "/b", "src/b.py", 3),
        a_link("backoffice", "/linked"),
        a_route("T07", "/c", "src/c.py", 5),
    )


INTERFACES: List[InterfaceConfig] = [an_interface("backoffice", "F4"), an_interface("T07")]


class TestScreenCoverage:
    def test_each_route_screen_is_a_screen_item_named_proposed(self, tmp_path: Path) -> None:
        first = ScreenCoverage(tmp_path, FOLDER).items(two_owners(), INTERFACES)[0]
        assert ScreenCoverage.PROPOSED == " (Proposed)"
        assert first.owner == "F4"
        assert [(item.kind, item.name, item.file, item.line, item.owner, item.pack) for item in first.items] == [
            (CodeItemKind.SCREEN, "/b (Proposed)", "src/b.py", 3, "F4", "python"),
            (CodeItemKind.SCREEN, "/a (Proposed)", "src/z.py", 1, "F4", "python"),
        ]

    def test_an_interface_without_a_screens_owner_is_owned_by_its_name(self, tmp_path: Path) -> None:
        owned = ScreenCoverage(tmp_path, FOLDER).items(two_owners(), INTERFACES)
        assert [screens.owner for screens in owned] == ["F4", "T07"]
        assert [(item.name, item.owner) for item in owned[1].items] == [("/c (Proposed)", "T07")]

    def test_the_owners_are_sorted_whatever_the_order_of_the_screens(self, tmp_path: Path) -> None:
        inventory = an_inventory(a_route("T07", "/c", "src/a.py", 1), a_route("backoffice", "/a", "src/z.py", 1))
        owned = ScreenCoverage(tmp_path, FOLDER).items(inventory, INTERFACES)
        assert [screens.owner for screens in owned] == ["F4", "T07"]

    def test_screens_found_by_links_give_no_item(self, tmp_path: Path) -> None:
        inventory = an_inventory(a_link("backoffice", "/linked"))
        assert ScreenCoverage(tmp_path, FOLDER).items(inventory, INTERFACES) == []

    def test_write_puts_the_rows_of_each_owner_in_its_coverage_file(self, tmp_path: Path) -> None:
        assert ScreenCoverage(tmp_path, FOLDER).write(two_owners(), INTERFACES) == 3
        first = SpecCoverageFile(tmp_path, FOLDER, "F4").rows()
        second = SpecCoverageFile(tmp_path, FOLDER, "T07").rows()
        assert [(row.kind, row.item, row.file, row.evidence_line) for row in first] == [
            (CodeItemKind.SCREEN, "/b (Proposed)", "src/b.py", 3),
            (CodeItemKind.SCREEN, "/a (Proposed)", "src/z.py", 1),
        ]
        assert [row.item for row in second] == ["/c (Proposed)"]

    def test_a_second_write_adds_nothing_and_leaves_the_files_as_they_were(self, tmp_path: Path) -> None:
        coverage = ScreenCoverage(tmp_path, FOLDER)
        coverage.write(two_owners(), INTERFACES)
        paths = [SpecCoverageFile(tmp_path, FOLDER, owner).path for owner in ("F4", "T07")]
        before = [path.read_bytes() for path in paths]
        assert coverage.write(two_owners(), INTERFACES) == 0
        assert [path.read_bytes() for path in paths] == before
