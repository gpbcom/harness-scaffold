from __future__ import annotations

# First-party imports
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind


class TestTypeScriptPackScreens:
    def test_a_page_of_the_pages_folder_is_scanned_as_a_route_and_a_screen(self) -> None:
        path = "src/pages/about.vue"
        source = '<template><p/></template>\n<script setup lang="ts">\nconst title = "About";\n</script>\n'
        items = TypeScriptPack().scan(path, source)
        assert CodeItem(kind=CodeItemKind.ROUTE, name="/about", file=path, line=1) in items
        assert CodeItem(kind=CodeItemKind.SCREEN, name="/about", file=path, line=1) in items

    def test_a_router_file_keeps_its_route_and_screen_without_a_duplicate(self) -> None:
        path = "src/router/index.ts"
        source = "export default [{ path: '/a', component: A }];\n"
        assert TypeScriptPack().scan(path, source) == [
            CodeItem(kind=CodeItemKind.ROUTE, name="/a", file=path, line=1, last_line=1),
            CodeItem(kind=CodeItemKind.SCREEN, name="A", file=path, line=1, last_line=1),
        ]
