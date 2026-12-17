from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.convention.base.scanner import RuleScanner


class LazyLogScanner(RuleScanner):
    """A log call uses lazy ``%s`` arguments, never an f-string, ``.format`` or a concatenation."""

    RULE: ClassVar[str] = "lazy-log"
    TITLE: ClassVar[str] = "lazy log"
    LOG_METHODS: ClassVar[FrozenSet[str]] = frozenset({"debug", "info", "warning", "error", "exception", "critical"})

    def _is_log_call(self, node: ast.AST) -> bool:
        return (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in self.LOG_METHODS
            and ast.unparse(node.func.value).endswith("logger")
        )

    def _eager(self, message: ast.expr) -> bool:
        if isinstance(message, ast.JoinedStr):
            return True
        if isinstance(message, ast.BinOp) and isinstance(message.op, (ast.Mod, ast.Add)):
            return True
        return (
            isinstance(message, ast.Call) and isinstance(message.func, ast.Attribute) and message.func.attr == "format"
        )

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for node in ast.walk(self.parse(path)):
                if not (isinstance(node, ast.Call) and node.args and self._is_log_call(node)):
                    continue
                if self._eager(node.args[0]):
                    found.append(f"{self.where(path, node.lineno)} the log message is not lazy")
        return sorted(found)
