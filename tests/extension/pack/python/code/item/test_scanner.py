from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.code.item.scanner import PythonCodeItemScanner
from hscaffold.extension.pack.scanner import CodeItemScanner
from hscaffold.model.extension.pack.enums import CodeItemKind


class TestPythonCodeItemScanner:
    def _found(self, source: str, path: str = "src/app.py") -> List[Tuple[CodeItemKind, str, int, Optional[int]]]:
        items = PythonCodeItemScanner().items_of(path, source)
        return [(item.kind, item.name, item.line, item.last_line) for item in items]

    def test_it_is_a_code_item_scanner_with_the_python_kinds_and_extension(self) -> None:
        assert issubclass(PythonCodeItemScanner, CodeItemScanner)
        assert PythonCodeItemScanner.KINDS == (
            CodeItemKind.EVENT,
            CodeItemKind.JOB,
            CodeItemKind.ROUTE,
            CodeItemKind.SCREEN,
            CodeItemKind.STATE,
        )
        assert PythonCodeItemScanner.EXTENSIONS == (".py",)

    @pytest.mark.parametrize(
        ("method", "kind_name"),
        [
            ("get", "GET"),
            ("post", "POST"),
            ("put", "PUT"),
            ("patch", "PATCH"),
            ("delete", "DELETE"),
            ("options", "OPTIONS"),
            ("head", "HEAD"),
        ],
    )
    def test_a_route_of_each_http_method_is_found(self, method: str, kind_name: str) -> None:
        source = f'@app.{method}("/items")\ndef handler():\n    return 1\n'
        assert self._found(source) == [(CodeItemKind.ROUTE, f"{kind_name} /items", 1, 3)]

    def test_a_route_line_is_the_decorator_and_last_line_the_end_of_the_function(self) -> None:
        source = "import os\n\n\n@app.get('/a')\nasync def handler():\n    x = 1\n    return x\n\n\nVALUE = 1\n"
        assert self._found(source) == [(CodeItemKind.ROUTE, "GET /a", 4, 7)]

    def test_the_path_may_be_the_path_keyword(self) -> None:
        source = '@app.post(path="/things")\ndef handler(): ...\n'
        assert self._found(source) == [(CodeItemKind.ROUTE, "POST /things", 1, 2)]

    def test_api_route_gives_one_item_per_method(self) -> None:
        source = '@app.api_route("/multi", methods=["POST", "GET"])\ndef handler(): ...\n'
        assert self._found(source) == [
            (CodeItemKind.ROUTE, "GET /multi", 1, 2),
            (CodeItemKind.ROUTE, "POST /multi", 1, 2),
        ]

    def test_api_route_without_methods_is_a_get(self) -> None:
        source = '@app.api_route("/plain")\ndef handler(): ...\n'
        assert self._found(source) == [(CodeItemKind.ROUTE, "GET /plain", 1, 2)]

    def test_a_websocket_route_is_found(self) -> None:
        source = '@app.websocket("/ws")\nasync def handler(socket): ...\n'
        assert self._found(source) == [(CodeItemKind.ROUTE, "WEBSOCKET /ws", 1, 2)]

    def test_the_literal_prefix_of_the_router_is_joined_to_the_path(self) -> None:
        source = (
            "from fastapi import APIRouter\n"
            "\n"
            'router = APIRouter(prefix="/api/v1")\n'
            "\n"
            '@router.get("/items")\n'
            "def handler(): ...\n"
        )
        assert self._found(source) == [(CodeItemKind.ROUTE, "GET /api/v1/items", 5, 6)]

    def test_an_empty_path_gives_the_prefix_alone(self) -> None:
        source = 'router = APIRouter(prefix="/api")\n\n@router.get("")\ndef handler(): ...\n'
        assert self._found(source) == [(CodeItemKind.ROUTE, "GET /api", 3, 4)]

    @pytest.mark.parametrize(
        "decorator",
        [
            "@app.get(PATH)",
            "@app.get(f'/x/{y}')",
            "@app.get('items')",
            "@app.get()",
            "@app.get(path=PATH)",
            "@app.get(1)",
        ],
    )
    def test_a_decorator_whose_path_is_no_literal_is_no_route(self, decorator: str) -> None:
        assert self._found(f"{decorator}\ndef handler(): ...\n") == []

    def test_a_plain_function_is_nothing(self) -> None:
        assert self._found("def handler():\n    return 1\n") == []

    @pytest.mark.parametrize("name", ["cron", "job", "periodic_task", "scheduled_job", "shared_task", "task"])
    @pytest.mark.parametrize("called", [True, False])
    def test_a_job_decorator_is_found_called_or_not(self, name: str, called: bool) -> None:
        decorator = f"@queue.{name}(1)" if called else f"@{name}"
        source = f"{decorator}\ndef nightly():\n    pass\n"
        assert self._found(source) == [(CodeItemKind.JOB, "nightly", 1, 3)]

    def test_a_decorator_that_is_no_job_name_is_nothing(self) -> None:
        assert self._found("@cached\ndef nightly(): ...\n") == []

    def test_a_class_with_an_event_base_is_an_event(self) -> None:
        source = "class Other: ...\n\n\nclass OrderPlacedEvent(BaseEvent):\n    id: int\n\n\nclass Plain(Base): ...\n"
        assert self._found(source) == [(CodeItemKind.EVENT, "OrderPlacedEvent", 4, 5)]

    @pytest.mark.parametrize("base", ["Event", "DomainEvent", "events.DomainEvent"])
    def test_a_base_whose_last_name_ends_with_event_makes_an_event(self, base: str) -> None:
        assert self._found(f"class Created({base}): ...\n") == [(CodeItemKind.EVENT, "Created", 1, 1)]

    def test_a_base_that_does_not_end_with_event_makes_no_event(self) -> None:
        assert self._found("class Created(EventBus): ...\n") == []

    def test_the_members_of_a_state_enum_are_states(self) -> None:
        source = 'from enum import Enum\n\nclass OrderState(Enum):\n    OPEN = "open"\n    CLOSED = "closed"\n'
        assert self._found(source) == [
            (CodeItemKind.STATE, "OrderState.OPEN", 4, 4),
            (CodeItemKind.STATE, "OrderState.CLOSED", 5, 5),
        ]

    @pytest.mark.parametrize(
        ("class_name", "base"),
        [("JobStatus", "StrEnum"), ("JobState", "IntEnum"), ("JobState", "enum.Enum"), ("JobStatus", "Enum")],
    )
    def test_each_state_class_form_is_found(self, class_name: str, base: str) -> None:
        source = f"class {class_name}({base}):\n    A = 1\n"
        assert self._found(source) == [(CodeItemKind.STATE, f"{class_name}.A", 2, 2)]

    @pytest.mark.parametrize(
        "header",
        ["class Colour(Enum):", "class JobState(Base):", "class JobState:", "class StateMachine(Enum):"],
    )
    def test_a_class_that_is_not_a_state_enum_gives_no_state(self, header: str) -> None:
        assert self._found(f"{header}\n    A = 1\n") == []

    def test_a_multiline_state_member_has_its_own_last_line(self) -> None:
        source = "class JobState(Enum):\n    A = (\n        1,\n    )\n    B = 2\n"
        assert self._found(source) == [
            (CodeItemKind.STATE, "JobState.A", 2, 4),
            (CodeItemKind.STATE, "JobState.B", 5, 5),
        ]

    def test_nested_functions_and_methods_are_found(self) -> None:
        source = (
            "class Api:\n"
            '    @app.get("/method")\n'
            "    def method(self): ...\n"
            "\n"
            "def outer():\n"
            "    @task\n"
            "    def inner():\n"
            "        pass\n"
            "    return inner\n"
        )
        assert self._found(source) == [
            (CodeItemKind.ROUTE, "GET /method", 2, 3),
            (CodeItemKind.JOB, "inner", 6, 8),
        ]

    def test_items_are_sorted_by_line_then_name(self) -> None:
        source = (
            "@app.get('/z')\ndef z(): ...\n\n"
            "class AEvent(Event): ...\n\n"
            "@app.api_route('/m', methods=['PUT', 'DELETE'])\ndef m(): ...\n"
        )
        lines = [(name, line) for _, name, line, _ in self._found(source)]
        assert lines == [("GET /z", 1), ("AEvent", 4), ("DELETE /m", 6), ("PUT /m", 6)]

    def test_the_file_is_given_with_posix_separators(self) -> None:
        items = PythonCodeItemScanner().items_of("src\\demo\\app.py", "@app.get('/a')\ndef f(): ...\n")
        assert [item.file for item in items] == ["src/demo/app.py"]

    def test_a_windows_path_gives_the_same_items_as_the_posix_one(self) -> None:
        source = "@app.get('/a')\ndef f(): ...\n\nclass XEvent(Event): ...\n"
        posix = PythonCodeItemScanner().items_of("src/demo/app.py", source)
        windows = PythonCodeItemScanner().items_of("src\\demo\\app.py", source)
        assert posix == windows
        assert posix

    def test_a_syntax_error_gives_one_gap_named_after_the_file(self) -> None:
        items = PythonCodeItemScanner().items_of("src/broken.py", "x = 1\ndef f(:\n")
        assert len(items) == 1
        assert items[0].kind == CodeItemKind.GAP
        assert items[0].name == "src/broken.py"
        assert items[0].file == "src/broken.py"
        assert items[0].line == 2

    def test_a_syntax_error_without_a_line_gives_a_gap_at_line_one(self) -> None:
        items = PythonCodeItemScanner().items_of("a.py", "<<<")
        assert [(item.kind, item.line) for item in items] == [(CodeItemKind.GAP, 1)]

    @pytest.mark.parametrize("path", ["README.md", "app.ts", "notes.txt", "Makefile"])
    def test_a_file_that_is_not_python_gives_nothing(self, path: str) -> None:
        assert PythonCodeItemScanner().items_of(path, "@app.get('/a')\ndef f(: <<<\n") == []

    def test_an_empty_source_gives_nothing(self) -> None:
        assert PythonCodeItemScanner().items_of("a.py", "") == []

    def test_crlf_source_gives_the_same_items_as_lf(self) -> None:
        source = '@app.get("/a")\ndef f():\n    return 1\n\n\nclass XEvent(Event): ...\n'
        assert self._found(source.replace("\n", "\r\n")) == self._found(source)
        assert self._found(source)

    def test_the_scanned_code_is_never_run(self, tmp_path: Path) -> None:
        marker = tmp_path / "ran.txt"
        source = (
            "import a_module_that_does_not_exist_anywhere\n"
            f"open({str(marker)!r}, 'w').write('x')\n"
            "@app.get('/a')\n"
            "def f(): ...\n"
        )
        assert self._found(source) == [(CodeItemKind.ROUTE, "GET /a", 3, 4)]
        assert not marker.exists()

    def test_scanning_twice_gives_the_same_items(self) -> None:
        scanner = PythonCodeItemScanner()
        source = "@app.get('/a')\ndef f(): ...\n"
        assert scanner.items_of("a.py", source) == scanner.items_of("a.py", source)
