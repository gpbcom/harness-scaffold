from __future__ import annotations

import ast
from typing import List, Optional

from tests.convention.base.rule import RuleScanner


class AsyncTestScanner(RuleScanner):
    """A test calls a coroutine through ``asyncio.run``: no ``async def test_``, no coroutine hook, no async plugin.

    ``tests/`` has no async test runner: a ``conftest.py`` that defines ``pytest_pyfunc_call`` to await a test, or an
    import of ``pytest_asyncio``, would be one, and an ``async def test_`` needs one.
    """

    PLUGIN = "pytest_asyncio"

    def _breach(self, node: ast.AST) -> Optional[str]:
        if isinstance(node, ast.AsyncFunctionDef) and node.name.startswith("test_"):
            return f"{node.name} is an async test"
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "pytest_pyfunc_call":
            return "defines pytest_pyfunc_call, an async test runner"
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [node.module or ""]
        else:
            return None
        return f"imports {self.PLUGIN}" if any(name.startswith(self.PLUGIN) for name in modules) else None

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.test_files():
            for node in ast.walk(self.parse(path)):
                breach = self._breach(node)
                if breach:
                    found.append(f"{self.where(path, getattr(node, 'lineno', 0))} {breach}")
        return sorted(found)
