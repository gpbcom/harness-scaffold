from __future__ import annotations

import ast
from typing import List, Optional

import pytest

from tests.convention.scanner.call.target import CallTarget


class TestCallTarget:
    def _resolved(self, source: str) -> List[Optional[str]]:
        tree = ast.parse(source)
        target = CallTarget(tree)
        return [target.dotted(node) for node in ast.walk(tree) if isinstance(node, ast.Call)]

    @pytest.mark.parametrize(
        ("source", "dotted"),
        [
            ("import socket\nsocket.socket()", "socket.socket"),
            ("import time\ntime.sleep(1)", "time.sleep"),
            ("import asyncio\nasyncio.to_thread(work)", "asyncio.to_thread"),
            ("import threading\nthreading.Thread(target=work)", "threading.Thread"),
            ("import httpx\nhttpx.AsyncClient()", "httpx.AsyncClient"),
        ],
    )
    def test_a_call_on_an_imported_module_resolves_to_its_dotted_name(self, source: str, dotted: str) -> None:
        assert self._resolved(source) == [dotted]

    @pytest.mark.parametrize(
        ("source", "dotted"),
        [
            ("import http.client\nhttp.client.HTTPConnection('host')", "http.client.HTTPConnection"),
            ("import urllib.request\nurllib.request.urlopen(url)", "urllib.request.urlopen"),
            (
                "import concurrent.futures\nconcurrent.futures.ThreadPoolExecutor()",
                "concurrent.futures.ThreadPoolExecutor",
            ),
            ("import a.b\na.b.c()", "a.b.c"),
            ("import a.b\na.c()", "a.c"),
        ],
    )
    def test_an_import_of_a_submodule_binds_its_root_package(self, source: str, dotted: str) -> None:
        assert self._resolved(source) == [dotted]

    @pytest.mark.parametrize(
        ("source", "dotted"),
        [
            ("import time as clock\nclock.sleep(1)", "time.sleep"),
            ("import a.b as x\nx.c()", "a.b.c"),
            ("import http.client as client\nclient.HTTPConnection('host')", "http.client.HTTPConnection"),
        ],
    )
    def test_an_alias_of_a_module_resolves_to_the_module_it_names(self, source: str, dotted: str) -> None:
        assert self._resolved(source) == [dotted]

    @pytest.mark.parametrize(
        ("source", "dotted"),
        [
            ("from time import sleep\nsleep(1)", "time.sleep"),
            ("from urllib.request import urlopen\nurlopen(url)", "urllib.request.urlopen"),
            ("from a.b import c\nc()", "a.b.c"),
        ],
    )
    def test_a_name_imported_from_a_module_resolves_to_its_full_path(self, source: str, dotted: str) -> None:
        assert self._resolved(source) == [dotted]

    @pytest.mark.parametrize(
        ("source", "dotted"),
        [
            ("from time import sleep as pause\npause(1)", "time.sleep"),
            ("from a.b import c as d\nd()", "a.b.c"),
        ],
    )
    def test_an_alias_of_an_imported_name_resolves_to_the_name_it_stands_for(self, source: str, dotted: str) -> None:
        assert self._resolved(source) == [dotted]

    @pytest.mark.parametrize(
        ("source", "dotted"),
        [
            ("from a import b\nb.c()", "a.b.c"),
            ("from concurrent import futures\nfutures.ThreadPoolExecutor()", "concurrent.futures.ThreadPoolExecutor"),
            ("from urllib import request as web\nweb.urlopen(url)", "urllib.request.urlopen"),
        ],
    )
    def test_an_attribute_of_an_imported_name_resolves_below_its_full_path(self, source: str, dotted: str) -> None:
        assert self._resolved(source) == [dotted]

    @pytest.mark.parametrize(
        "source",
        [
            "def work() -> None:\n    import time\n    time.sleep(1)",
            "class Worker:\n    def work(self) -> None:\n        from time import sleep\n        sleep(1)",
            "if TYPE_CHECKING:\n    import time\ntime.sleep(1)",
            "def work() -> None:\n    time.sleep(1)\n\nimport time",
        ],
    )
    def test_an_import_is_read_wherever_it_sits(self, source: str) -> None:
        assert self._resolved(source) == ["time.sleep"]

    @pytest.mark.parametrize(
        "source",
        [
            "print()",
            "run()",
            "self.client.get()",
            "self.x.y()",
            "import time\nclock.sleep(1)",
            "import a.b as x\na.b.c()",
            "from time import sleep as pause\nsleep(1)",
        ],
    )
    def test_a_call_whose_root_no_import_binds_resolves_to_nothing(self, source: str) -> None:
        assert self._resolved(source) == [None]

    @pytest.mark.parametrize(
        "source",
        [
            "from . import x\nx()",
            "from . import x\nx.run()",
            "from .tools import run\nrun()",
            "from ..package import module\nmodule.run()",
        ],
    )
    def test_a_name_bound_only_by_a_relative_import_resolves_to_nothing(self, source: str) -> None:
        assert self._resolved(source) == [None]

    def test_a_call_on_the_result_of_a_call_resolves_to_nothing_but_the_inner_call_resolves(self) -> None:
        source = "import asyncio\nasyncio.get_running_loop().run_in_executor(None, work)"

        assert self._resolved(source) == [None, "asyncio.get_running_loop"]

    @pytest.mark.parametrize(
        "source",
        [
            "handlers['name']()",
            "(lambda: None)()",
            "'text'.upper()",
            "(first or second).run()",
        ],
    )
    def test_a_call_whose_chain_does_not_end_on_a_name_resolves_to_nothing(self, source: str) -> None:
        assert self._resolved(source) == [None]
