from __future__ import annotations

import ast
from typing import ClassVar, List, Tuple

from tests.conventions.scanners.logs.log_scanner import LogScanner


class RaiseLogScanner(LogScanner):
    """A failure path logs at ERROR just before it raises, but ``raise self._unsupported(...)`` and abstract methods."""

    BLOCK_FIELDS: ClassVar[Tuple[str, ...]] = ("body", "orelse", "finalbody")
    NESTED_FIELDS: ClassVar[Tuple[str, ...]] = ("handlers", "cases")

    def _blocks(self, node: ast.stmt) -> List[List[ast.stmt]]:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return []
        blocks: List[List[ast.stmt]] = []
        for field in self.BLOCK_FIELDS:
            block = getattr(node, field, None)
            if isinstance(block, list):
                blocks.append(block)
        for field in self.NESTED_FIELDS:
            blocks.extend(item.body for item in getattr(node, field, None) or [])
        return blocks

    def _unlogged(self, block: List[ast.stmt]) -> List[ast.Raise]:
        found: List[ast.Raise] = []
        logged = False
        for statement in block:
            if isinstance(statement, ast.Raise):
                helper = isinstance(statement.exc, ast.Call) and self.name_of(statement.exc.func) == "_unsupported"
                if not logged and not helper:
                    found.append(statement)
            elif isinstance(statement, ast.Expr) and self.is_log_call(statement.value, self.ERROR_METHODS):
                logged = True
            for nested in self._blocks(statement):
                found.extend(self._unlogged(nested))
        return found

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.scanned_files():
            for name, node, holder in self.class_functions(self.parse(path).body):
                if holder or "abstractmethod" in self.decorator_names(node):
                    continue
                found.extend(
                    f"{self.where(path, raised.lineno)} {name}: the raise has no ERROR log before it"
                    for raised in self._unlogged(node.body)
                )
        return sorted(found)
