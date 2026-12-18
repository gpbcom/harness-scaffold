from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.typescript.code.scanner import TypeScriptCodeItemScanner
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind


class TestTypeScriptCodeItemScanner:
    DECLARATIONS: ClassVar[str] = (
        "export class Alpha {}\n"
        "abstract class Beta {}\n"
        "function gamma() {}\n"
        "async function delta() {}\n"
        "export default function epsilon() {}\n"
        "const zeta = (a: number) => a;\n"
        "const eta = function () {};\n"
    )

    def test_the_extensions_are_the_typescript_ones(self) -> None:
        assert TypeScriptCodeItemScanner.EXTENSIONS == (".ts", ".tsx", ".mts", ".cts", ".vue")

    def test_every_declaration_is_found_in_line_order(self) -> None:
        items = TypeScriptCodeItemScanner().items_of("src/a.ts", self.DECLARATIONS)
        expected = [
            (CodeItemKind.CLASS, "Alpha", 1),
            (CodeItemKind.CLASS, "Beta", 2),
            (CodeItemKind.FUNCTION, "gamma", 3),
            (CodeItemKind.FUNCTION, "delta", 4),
            (CodeItemKind.FUNCTION, "epsilon", 5),
            (CodeItemKind.FUNCTION, "zeta", 6),
            (CodeItemKind.FUNCTION, "eta", 7),
        ]
        assert items == [CodeItem(kind=kind, name=name, file="src/a.ts", line=line) for kind, name, line in expected]

    @pytest.mark.parametrize("extension", [".tsx", ".mts", ".cts", ".TS"])
    def test_the_other_typescript_extensions_are_scanned(self, extension: str) -> None:
        path = "src/a" + extension
        items = TypeScriptCodeItemScanner().items_of(path, "function run() {}\n")
        assert items == [CodeItem(kind=CodeItemKind.FUNCTION, name="run", file=path, line=1)]

    @pytest.mark.parametrize(
        "source",
        [
            "// function hidden() {}\n",
            "/* class Hidden {}\n function other() {} */\n",
            "const text = 'function hidden() {}';\n",
            'const text = "class Hidden {}";\n',
            "const text = `function hidden() {}`;\n",
        ],
    )
    def test_declarations_in_comments_and_literals_are_not_reported(self, source: str) -> None:
        assert TypeScriptCodeItemScanner().items_of("src/a.ts", source) == []

    def test_methods_inside_a_class_are_not_reported(self) -> None:
        source = "class Box {\n  open() {}\n  async close() {}\n  static make = () => 1;\n}\n"
        assert TypeScriptCodeItemScanner().items_of("src/a.ts", source) == [
            CodeItem(kind=CodeItemKind.CLASS, name="Box", file="src/a.ts", line=1)
        ]

    @pytest.mark.parametrize(
        "source",
        [
            "<template><p/></template>\n<script>\nfunction go() {}\n</script>\n",
            '<template><p/></template>\n<script setup lang="ts">\nfunction go() {}\n</script>\n',
        ],
    )
    def test_a_vue_file_gives_the_items_of_its_script_with_whole_file_lines(self, source: str) -> None:
        assert TypeScriptCodeItemScanner().items_of("src/App.vue", source) == [
            CodeItem(kind=CodeItemKind.FUNCTION, name="go", file="src/App.vue", line=3)
        ]

    def test_a_vue_file_without_a_script_gives_nothing(self) -> None:
        assert TypeScriptCodeItemScanner().items_of("src/App.vue", "<template><p/></template>\n") == []

    def test_a_route_is_found_in_a_router_file(self) -> None:
        source = "export const routes = [\n  { path: '/about', component: About },\n];\n"
        items = TypeScriptCodeItemScanner().items_of("src/router/index.ts", source)
        assert [(item.kind, item.name, item.file, item.line) for item in items] == [
            (CodeItemKind.ROUTE, "/about", "src/router/index.ts", 2),
            (CodeItemKind.SCREEN, "About", "src/router/index.ts", 2),
        ]

    @pytest.mark.parametrize(
        ("entry", "screen"),
        [
            ("{ path: '/about', component: About }", "About"),
            ("{ path: '/about', component: () => import('../views/AboutView.vue') }", "AboutView"),
            ("{ path: '/about', element: <About /> }", "About"),
            ("<Route path='/about' element={<About />} />", "About"),
        ],
    )
    def test_a_screen_is_named_after_its_component_in_each_of_the_three_forms(self, entry: str, screen: str) -> None:
        source = "export const routes = [\n  " + entry + ",\n];\n"
        items = TypeScriptCodeItemScanner().items_of("src/router/index.ts", source)
        assert self._screens(items) == [(screen, 2, 2)]

    def test_a_component_rendered_by_two_entries_is_one_screen_at_its_first_line(self) -> None:
        source = (
            "export const routes = [\n  { path: '/a', component: About },\n  { path: '/b', component: About },\n];\n"
        )
        items = TypeScriptCodeItemScanner().items_of("src/router/index.ts", source)
        assert self._screens(items) == [("About", 2, 2)]
        assert [item.name for item in items if item.kind == CodeItemKind.ROUTE] == ["/a", "/b"]

    def test_an_entry_with_no_component_gives_a_route_only(self) -> None:
        source = "export const routes = [\n  { path: '/old', redirect: '/new' },\n];\n"
        items = TypeScriptCodeItemScanner().items_of("src/router/index.ts", source)
        assert [(item.kind, item.name) for item in items] == [(CodeItemKind.ROUTE, "/old")]

    def test_a_component_outside_a_router_file_gives_no_screen(self) -> None:
        source = "export const routes = [\n  { path: '/about', component: About },\n];\n"
        items = TypeScriptCodeItemScanner().items_of("src/data.ts", source)
        assert self._screens(items) == []

    def test_the_last_line_of_a_route_is_the_last_line_of_its_entry(self) -> None:
        source = "export const routes = [\n  {\n    path: '/about',\n    component: About,\n  },\n];\n"
        items = TypeScriptCodeItemScanner().items_of("src/router/index.ts", source)
        route = next(item for item in items if item.kind == CodeItemKind.ROUTE)
        assert (route.line, route.last_line) == (2, 5)
        assert self._screens(items) == [("About", 2, 5)]

    def test_classes_functions_and_gaps_have_no_last_line(self) -> None:
        items = TypeScriptCodeItemScanner().items_of("src/a.ts", self.DECLARATIONS)
        assert [item.last_line for item in items] == [None] * len(items)
        gap = TypeScriptCodeItemScanner().items_of("src/a.ts", "function run() {")
        assert [item.last_line for item in gap] == [None]

    def test_the_kinds_of_the_retro_specs_are_routes_and_screens(self) -> None:
        assert TypeScriptCodeItemScanner.KINDS == (CodeItemKind.ROUTE, CodeItemKind.SCREEN)

    def test_the_pack_scans_routes_and_screens(self) -> None:
        source = "export const routes = [\n  { path: '/about', component: About },\n];\n"
        items = TypeScriptPack().scan("src/router/index.ts", source)
        assert [(item.kind, item.name, item.line) for item in items] == [
            (CodeItemKind.ROUTE, "/about", 2),
            (CodeItemKind.SCREEN, "About", 2),
        ]

    def test_the_pack_scans_the_kinds_of_routes_and_screens(self) -> None:
        assert TypeScriptPack().scanned_kinds() == [CodeItemKind.ROUTE, CodeItemKind.SCREEN]

    @staticmethod
    def _screens(items: List[CodeItem]) -> List[Tuple[str, int, Optional[int]]]:
        return [(item.name, item.line, item.last_line) for item in items if item.kind == CodeItemKind.SCREEN]

    def test_the_same_entry_outside_a_router_file_is_no_route(self) -> None:
        source = "export const routes = [\n  { path: '/about', component: About },\n];\n"
        items = TypeScriptCodeItemScanner().items_of("src/data.ts", source)
        assert [item for item in items if item.kind == CodeItemKind.ROUTE] == []

    @pytest.mark.parametrize(
        ("source", "line"),
        [
            ("function run() {", 1),
            ("function run() {}\n}\n", 2),
            ("/* never closed", 1),
        ],
    )
    def test_a_file_that_cannot_be_parsed_gives_one_gap(self, source: str, line: int) -> None:
        items = TypeScriptCodeItemScanner().items_of("src/a.ts", source)
        assert len(items) == 1
        assert items[0].kind == CodeItemKind.GAP
        assert items[0].file == "src/a.ts"
        assert items[0].line == line

    @pytest.mark.parametrize("path", ["notes.txt", "main.py", "index.js"])
    def test_a_file_of_another_language_gives_nothing(self, path: str) -> None:
        assert TypeScriptCodeItemScanner().items_of(path, "function run() {}\n") == []

    def test_an_empty_source_gives_nothing(self) -> None:
        assert TypeScriptCodeItemScanner().items_of("src/a.ts", "") == []

    def test_windows_line_endings_give_the_same_lines(self) -> None:
        scanner = TypeScriptCodeItemScanner()
        crlf = self.DECLARATIONS.replace("\n", "\r\n")
        assert scanner.items_of("src/a.ts", crlf) == scanner.items_of("src/a.ts", self.DECLARATIONS)

    def test_a_backslash_path_gives_a_file_with_slashes(self) -> None:
        items: List[CodeItem] = TypeScriptCodeItemScanner().items_of("src\\sub\\a.ts", "function run() {}\n")
        assert items == [CodeItem(kind=CodeItemKind.FUNCTION, name="run", file="src/sub/a.ts", line=1)]

    def test_two_calls_give_equal_answers(self) -> None:
        scanner = TypeScriptCodeItemScanner()
        assert scanner.items_of("src/a.ts", self.DECLARATIONS) == scanner.items_of("src/a.ts", self.DECLARATIONS)
