from __future__ import annotations

# Standard library imports
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.route.route import PythonRouteScanner
from hscaffold.extension.pack.scanner import CodeItemScanner
from hscaffold.model.extension.pack.enums import CodeItemKind


class TestPythonRouteScanner:
    def _found(self, source: str, path: str = "src/web.py") -> List[Tuple[CodeItemKind, str, str, int, Optional[int]]]:
        items = PythonRouteScanner().items_of(path, source)
        return [(item.kind, item.name, item.file, item.line, item.last_line) for item in items]

    def _screen(
        self, route: str, function: str, line: int, last_line: int
    ) -> List[Tuple[CodeItemKind, str, str, int, Optional[int]]]:
        return [
            (CodeItemKind.ROUTE, route, "src/web.py", line, last_line),
            (CodeItemKind.SCREEN, function, "src/web.py", line, last_line),
        ]

    def test_it_is_a_code_item_scanner_that_finds_routes_and_screens_in_python_files(self) -> None:
        assert issubclass(PythonRouteScanner, CodeItemScanner)
        assert PythonRouteScanner.KINDS == (CodeItemKind.ROUTE, CodeItemKind.SCREEN)
        assert PythonRouteScanner.EXTENSIONS == (".py",)
        assert PythonRouteScanner.PAGE_CALLS == ("TemplateResponse", "HTMLResponse", "render_template")
        assert PythonRouteScanner.PAGE_DECORATORS == ("get", "route")

    @pytest.mark.parametrize("keyword", ["def", "async def"])
    def test_a_fastapi_route_with_an_html_response_class_is_a_screen(self, keyword: str) -> None:
        source = (
            f'@router.get("/users", response_class=HTMLResponse)\n{keyword} users_page():\n    x = 1\n    return x\n'
        )
        assert self._found(source) == self._screen("GET /users", "users_page", 1, 4)

    @pytest.mark.parametrize(
        "call",
        [
            'templates.TemplateResponse("users.html", {})',
            'TemplateResponse("users.html", {})',
            'HTMLResponse("<h1>Users</h1>")',
            'responses.HTMLResponse("<h1>Users</h1>")',
            'render_template("users.html")',
            'flask.render_template("users.html")',
        ],
    )
    def test_a_handler_that_calls_a_page_call_is_a_screen(self, call: str) -> None:
        source = f'@router.get("/users")\nasync def users_page(request):\n    return {call}\n'
        assert self._found(source) == self._screen("GET /users", "users_page", 1, 3)

    @pytest.mark.parametrize(
        "decorator",
        [
            '@app.route("/")',
            '@app.route("/", methods=["GET"])',
            '@app.route("/", methods=["GET", "POST"])',
            '@app.route(path="/")',
        ],
    )
    def test_a_flask_route_that_renders_a_template_and_answers_get_is_a_screen(self, decorator: str) -> None:
        source = f'{decorator}\ndef home():\n    return render_template("home.html")\n'
        assert self._found(source) == self._screen("GET /", "home", 1, 3)

    @pytest.mark.parametrize(
        "decorator",
        [
            '@app.route("/", methods=["POST"])',
            '@app.post("/", response_class=HTMLResponse)',
            "@app.get(PATH, response_class=HTMLResponse)",
        ],
    )
    def test_a_decorator_that_declares_no_get_page_gives_nothing(self, decorator: str) -> None:
        source = f'{decorator}\ndef home():\n    return render_template("home.html")\n'
        assert self._found(source) == []

    @pytest.mark.parametrize(
        "source",
        [
            '@router.get("/api/users")\ndef users():\n    return {"users": []}\n',
            '@router.get("/api/users", response_class=JSONResponse)\ndef users():\n    return {"users": []}\n',
            '@app.route("/api/users")\ndef users():\n    return {"users": []}\n',
            '@queue.task\ndef nightly():\n    return render_template("mail.html")\n',
            'def users_page():\n    return render_template("users.html")\n',
            "class UsersPage(HTMLResponse):\n    pass\n",
        ],
    )
    def test_code_that_serves_no_page_gives_nothing(self, source: str) -> None:
        assert self._found(source) == []

    def test_the_lines_are_the_decorator_and_the_end_of_the_function(self) -> None:
        source = (
            "import os\n"
            "\n"
            "@login_required\n"
            '@app.route("/a")\n'
            "@cached\n"
            "def page():\n"
            "    x = 1\n"
            "    return render_template('a.html')\n"
            "\n"
            "VALUE = 1\n"
        )
        assert self._found(source) == self._screen("GET /a", "page", 4, 8)

    def test_the_items_are_ordered_by_line_then_kind_then_name(self) -> None:
        source = (
            '@app.get("/z", response_class=HTMLResponse)\n'
            "def zed():\n"
            "    return 1\n"
            "\n"
            "class Views:\n"
            '    @app.route("/b")\n'
            "    def beta(self):\n"
            '        return render_template("b.html")\n'
            "\n"
            '@app.get("/a", response_class=HTMLResponse)\n'
            "def alpha():\n"
            "    return 1\n"
        )
        assert self._found(source) == [
            *self._screen("GET /z", "zed", 1, 3),
            *self._screen("GET /b", "beta", 6, 8),
            *self._screen("GET /a", "alpha", 10, 12),
        ]

    @pytest.mark.parametrize("path", ["src/web.ts", "templates/users.html", "README.md", "src/web"])
    def test_a_file_that_is_not_python_gives_nothing(self, path: str) -> None:
        source = '@router.get("/users", response_class=HTMLResponse)\ndef users_page():\n    return 1\n'
        assert self._found(source, path) == []

    @pytest.mark.parametrize("source", ["<<<", "x = 1\n\ndef (:\n", "x = '\x00'\n"])
    def test_a_source_that_does_not_parse_gives_one_gap_and_never_raises(self, source: str) -> None:
        items = PythonRouteScanner().items_of("src/web.py", source)
        assert [(item.kind, item.file, item.line) for item in items] == [(CodeItemKind.GAP, "src/web.py", 1)]
