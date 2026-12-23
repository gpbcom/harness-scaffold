from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.typescript.route.route import TypeScriptRouteScanner
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind


class TestTypeScriptRouteScanner:
    SOURCE: ClassVar[str] = "export default function Page() {\n  return null;\n}\n"
    UNPARSABLE: ClassVar[str] = "const text = 'never ends;\n}}} ((\n"

    @pytest.mark.parametrize("source", [SOURCE, UNPARSABLE])
    @pytest.mark.parametrize(
        ("path", "route"),
        [
            ("pages/index.vue", "/"),
            ("src/pages/users/[id].tsx", "/users/[id]"),
            ("pages/users/index.tsx", "/users"),
            ("app/page.tsx", "/"),
            ("app/(shop)/cart/page.tsx", "/cart"),
        ],
    )
    def test_a_page_file_gives_its_route_and_its_screen(self, path: str, route: str, source: str) -> None:
        expected: List[CodeItem] = [
            CodeItem(kind=CodeItemKind.ROUTE, name=route, file=path, line=1),
            CodeItem(kind=CodeItemKind.SCREEN, name=route, file=path, line=1),
        ]
        assert TypeScriptRouteScanner().items_of(path, source) == expected

    @pytest.mark.parametrize(
        "path",
        ["pages/_app.tsx", "pages/api/items.ts", "src/components/Button.vue", "app/layout.tsx", "README.md"],
    )
    def test_a_file_that_is_no_page_gives_nothing(self, path: str) -> None:
        assert TypeScriptRouteScanner().items_of(path, self.SOURCE) == []
