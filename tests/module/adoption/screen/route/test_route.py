from __future__ import annotations

# Standard library imports
import hashlib
import logging
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.module.adoption.screen.route.route import ScreenRouteFinder
from tests.module.adoption.screen.route.stand_in_pack import StandInPack


class TestScreenRouteFinder:
    RETRO: ClassVar[str] = "docs/harness/retro-specs"
    PAGES: ClassVar[str] = (
        "router = APIRouter()\n"
        "\n"
        '@router.get("/users", response_class=HTMLResponse)\n'
        "def users_page():\n"
        '    return "<h1>Users</h1>"\n'
        "\n"
        '@router.get("/about")\n'
        "async def about_page(request):\n"
        '    return templates.TemplateResponse("about.html", {"request": request})\n'
        "\n"
        '@router.get("/help", response_class=HTMLResponse)\n'
        "def help_page():\n"
        '    return "<h1>Help</h1>"\n'
        "\n"
        '@router.get("/api/users")\n'
        "def users():\n"
        '    return {"users": []}\n'
    )

    def _interface(self) -> InterfaceConfig:
        return InterfaceConfig(name="shop", kind=InterfaceKind.MOBILE)

    def _write(self, root: Path, relative: str, source: str = "") -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")

    def _project(self, root: Path) -> None:
        self._write(root, "app/web/pages.py", self.PAGES)
        self._write(root, "node_modules/library/pages.py", self.PAGES.replace('"/', '"/library/'))
        self._write(root, f"{self.RETRO}/pages.py", self.PAGES.replace('"/', '"/retro/'))

    def _hashes(self, root: Path) -> Dict[str, str]:
        return {
            path.relative_to(root).as_posix(): (hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else "")
            for path in root.rglob("*")
        }

    def _item(self, kind: CodeItemKind, name: str, file: str, line: int) -> CodeItem:
        return CodeItem(kind=kind, name=name, file=file, line=line)

    def _pair(self, route: str, file: str, line: int) -> List[CodeItem]:
        return [
            self._item(CodeItemKind.ROUTE, route, file, line),
            self._item(CodeItemKind.SCREEN, "page", file, line),
        ]

    def _places(self, screens: List[FoundScreen]) -> List[Tuple[str, Optional[str], Optional[int]]]:
        return [(screen.route, screen.file, screen.line) for screen in screens]

    def test_each_page_route_of_a_project_is_found_as_a_screen(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        finder = ScreenRouteFinder(tmp_path, [("python", PythonPack())], skipped=[self.RETRO])
        screens = finder.find(self._interface())
        assert self._places(screens) == [
            ("/about", "app/web/pages.py", 7),
            ("/help", "app/web/pages.py", 11),
            ("/users", "app/web/pages.py", 3),
        ]
        for screen in screens:
            assert screen.interface == "shop"
            assert screen.kind is InterfaceKind.MOBILE
            assert screen.origin == "route"
            assert screen.pack == "python"

    def test_finding_the_screens_changes_no_file_of_the_project(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        before = self._hashes(tmp_path)
        ScreenRouteFinder(tmp_path, [("python", PythonPack())], skipped=[self.RETRO]).find(self._interface())
        assert self._hashes(tmp_path) == before

    def test_the_skipped_folders_are_the_listed_ones(self) -> None:
        assert ScreenRouteFinder.SKIPPED_FOLDERS == (".git", "node_modules", ".venv", "__pycache__", "dist", "build")

    @pytest.mark.parametrize(
        "relative",
        [
            ".git/hooks/page.py",
            ".venv/lib/page.py",
            ".hidden/page.py",
            "__pycache__/page.py",
            "app/build/page.py",
            "app/dist/page.py",
            "web/node_modules/page.py",
            "specs/retro/page.py",
        ],
    )
    def test_a_file_of_a_left_out_folder_is_not_scanned(self, tmp_path: Path, relative: str) -> None:
        self._write(tmp_path, relative)
        self._write(tmp_path, "app/page.py")
        pack = StandInPack([])
        ScreenRouteFinder(tmp_path, [("stand-in", pack)], skipped=["specs/retro"]).find(self._interface())
        assert pack.paths == ["app/page.py"]

    def test_every_other_file_is_scanned_in_sorted_order(self, tmp_path: Path) -> None:
        for relative in ("web/b.ts", "app/z.py", "app/a.py"):
            self._write(tmp_path, relative)
        pack = StandInPack([])
        ScreenRouteFinder(tmp_path, [("stand-in", pack)]).find(self._interface())
        assert pack.paths == ["app/a.py", "app/z.py", "web/b.ts"]

    def test_a_pack_that_scans_no_screen_is_never_asked_to_scan(self, tmp_path: Path) -> None:
        self._write(tmp_path, "page.py")
        pack = StandInPack(self._pair("GET /a", "page.py", 1), kinds=[CodeItemKind.ROUTE])
        screens = ScreenRouteFinder(tmp_path, [("stand-in", pack)]).find(self._interface())
        assert screens == []
        assert pack.paths == []

    @pytest.mark.parametrize(("name", "route"), [("GET /a", "/a"), ("/about", "/about")])
    def test_the_route_is_the_last_word_of_the_route_item(self, tmp_path: Path, name: str, route: str) -> None:
        self._write(tmp_path, "page.py")
        pack = StandInPack(self._pair(name, "page.py", 4))
        screens = ScreenRouteFinder(tmp_path, [("stand-in", pack)]).find(self._interface())
        assert self._places(screens) == [(route, "page.py", 4)]
        assert screens[0].pack == "stand-in"

    @pytest.mark.parametrize(
        "items",
        [
            [(CodeItemKind.SCREEN, "page", 1)],
            [(CodeItemKind.ROUTE, "GET /a", 1)],
            [(CodeItemKind.ROUTE, "GET /a", 1), (CodeItemKind.SCREEN, "page", 2)],
            [(CodeItemKind.ROUTE, "GET users", 1), (CodeItemKind.SCREEN, "page", 1)],
            [(CodeItemKind.GAP, "GET /a", 1), (CodeItemKind.SCREEN, "page", 1)],
            [(CodeItemKind.JOB, "GET /a", 1), (CodeItemKind.SCREEN, "page", 1)],
        ],
    )
    def test_an_item_that_makes_no_pair_with_a_route_gives_no_screen(
        self, tmp_path: Path, items: List[Tuple[CodeItemKind, str, int]]
    ) -> None:
        self._write(tmp_path, "page.py")
        pack = StandInPack([self._item(kind, name, "page.py", line) for kind, name, line in items])
        assert ScreenRouteFinder(tmp_path, [("stand-in", pack)]).find(self._interface()) == []

    def test_a_route_of_another_file_is_not_paired_with_a_screen(self, tmp_path: Path) -> None:
        self._write(tmp_path, "a.py")
        self._write(tmp_path, "b.py")
        pack = StandInPack(
            [
                self._item(CodeItemKind.ROUTE, "GET /a", "a.py", 1),
                self._item(CodeItemKind.SCREEN, "page", "b.py", 1),
            ]
        )
        assert ScreenRouteFinder(tmp_path, [("stand-in", pack)]).find(self._interface()) == []

    def test_a_route_served_twice_keeps_the_first_by_file_and_line(self, tmp_path: Path) -> None:
        self._write(tmp_path, "a.py")
        self._write(tmp_path, "b.py")
        first = StandInPack(self._pair("GET /a", "b.py", 1))
        second = StandInPack(self._pair("GET /a", "a.py", 9) + self._pair("GET /a", "a.py", 5))
        finder = ScreenRouteFinder(tmp_path, [("first", first), ("second", second)])
        screens = finder.find(self._interface())
        assert self._places(screens) == [("/a", "a.py", 5)]
        assert screens[0].pack == "second"

    def test_an_unreadable_file_is_skipped_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        self._write(tmp_path, "page.py")
        (tmp_path / "binary.py").write_bytes(b"\xff\xfe\x00\xff")
        pack = StandInPack(self._pair("GET /a", "page.py", 1))
        screens = ScreenRouteFinder(tmp_path, [("stand-in", pack)]).find(self._interface())
        assert self._places(screens) == [("/a", "page.py", 1)]
        assert pack.paths == ["page.py"]
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_the_python_pack_is_a_scanner_of_screens(self, tmp_path: Path) -> None:
        assert ScreenRouteFinder(tmp_path, [("python", PythonPack())]).has_scanner() is True

    def test_one_pack_that_scans_screens_is_enough(self, tmp_path: Path) -> None:
        finder = ScreenRouteFinder(tmp_path, [("generic", GenericPack()), ("python", PythonPack())])
        assert finder.has_scanner() is True

    def test_a_pack_that_scans_no_screen_is_no_scanner(self, tmp_path: Path) -> None:
        assert ScreenRouteFinder(tmp_path, [("generic", GenericPack())]).has_scanner() is False

    def test_no_pack_is_no_scanner(self, tmp_path: Path) -> None:
        assert ScreenRouteFinder(tmp_path, []).has_scanner() is False
