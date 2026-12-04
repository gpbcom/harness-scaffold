from __future__ import annotations

import ast
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner


class LoggerPassedScanner(RuleScanner):
    """Code of ``src/`` never passes a logger when it creates a class: each class makes its own.

    A constructor still hands its own ``logger`` parameter to ``super().__init__``.
    """

    def _is_super_init(self, call: ast.Call) -> bool:
        return (
            isinstance(call.func, ast.Attribute)
            and call.func.attr == "__init__"
            and ast.unparse(call.func.value) == "super()"
        )

    def _is_logger(self, node: ast.expr) -> bool:
        if isinstance(node, ast.Name):
            return node.id == "logger"
        return isinstance(node, ast.Attribute) and node.attr == "logger"

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for node in ast.walk(self.parse(path)):
                if not isinstance(node, ast.Call) or self._is_super_init(node):
                    continue
                passed = any(keyword.arg == "logger" for keyword in node.keywords) or any(
                    self._is_logger(argument) for argument in node.args
                )
                if passed:
                    found.append(f"{self.where(path, node.lineno)} {ast.unparse(node.func)} is given a logger")
        return sorted(found)
