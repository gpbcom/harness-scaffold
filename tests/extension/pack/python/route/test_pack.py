from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.extension.pack.enums import CodeItemKind


class TestPythonPackScreens:
    PAGE_MODULE: ClassVar[str] = (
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
        '@router.get("/api/users")\n'
        "def users():\n"
        '    return {"users": []}\n'
    )
    API_MODULE: ClassVar[str] = (
        '@router.get("/api/users")\n'
        "def users():\n"
        '    return {"users": []}\n'
        "\n"
        '@router.post("/api/users")\n'
        "def create():\n"
        "    return {}\n"
    )

    def _found(self, source: str) -> List[Tuple[CodeItemKind, str, int, Optional[int]]]:
        items = PythonPack().scan("src/web.py", source)
        return [(item.kind, item.name, item.line, item.last_line) for item in items]

    def test_the_pack_lists_screens_among_its_scanned_kinds(self) -> None:
        assert CodeItemKind.SCREEN in PythonPack().scanned_kinds()

    def test_a_page_module_gives_its_screens_and_each_route_once(self) -> None:
        assert self._found(self.PAGE_MODULE) == [
            (CodeItemKind.ROUTE, "GET /users", 3, 5),
            (CodeItemKind.SCREEN, "users_page", 3, 5),
            (CodeItemKind.ROUTE, "GET /about", 7, 9),
            (CodeItemKind.SCREEN, "about_page", 7, 9),
            (CodeItemKind.ROUTE, "GET /api/users", 11, 13),
        ]

    def test_a_flask_page_gives_its_route_and_its_screen(self) -> None:
        source = '@app.route("/")\ndef home():\n    return render_template("home.html")\n'
        assert self._found(source) == [
            (CodeItemKind.ROUTE, "GET /", 1, 3),
            (CodeItemKind.SCREEN, "home", 1, 3),
        ]

    def test_a_module_with_only_api_routes_keeps_its_routes_and_has_no_screen(self) -> None:
        assert self._found(self.API_MODULE) == [
            (CodeItemKind.ROUTE, "GET /api/users", 1, 3),
            (CodeItemKind.ROUTE, "POST /api/users", 5, 7),
        ]

    def test_a_source_that_does_not_parse_gives_one_gap(self) -> None:
        assert [item.kind for item in PythonPack().scan("src/web.py", "x = 1\n\ndef (:\n")] == [CodeItemKind.GAP]
