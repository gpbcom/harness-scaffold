from __future__ import annotations

import ast
from typing import List

from tests.conventions.base.rule_scanner import FunctionNode
from tests.conventions.scanners.logs.log_scanner import LogScanner


class SilentFunctionScanner(LogScanner):
    """Every function of several statements logs, but constructors, abstract ones, data holders and per-event code."""

    def _count(self, node: FunctionNode) -> int:
        body = node.body
        first = body[0] if body else None
        doc = (
            isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str)
        )
        return len(body) - 1 if doc else len(body)

    def _exempt(self, node: FunctionNode, holder: bool) -> bool:
        decorators = self.decorator_names(node)
        if holder or node.name == "__init__" or {"abstractmethod", "overload"} & decorators:
            return True
        return "Runs for every event" in (ast.get_docstring(node) or "")

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.scanned_files():
            for name, node, holder in self.class_functions(self.parse(path).body):
                count = self._count(node)
                if count <= 1 or self._exempt(node, holder) or self.has_log_call(node, self.LOG_METHODS):
                    continue
                found.append(f"{self.where(path, node.lineno)} {name}: the function of {count} statements logs nothing")
        return sorted(found)
