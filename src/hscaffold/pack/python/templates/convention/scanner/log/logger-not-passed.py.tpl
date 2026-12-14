from __future__ import annotations

import ast
from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class LoggerPassedScanner(RuleScanner):
    """Code of ``src/`` never passes a logger when it creates a class: each class makes its own.

    ``super().__init__`` is no exception: a constructor stores its own ``logger`` and never hands it to its base.
    """

    RULE: ClassVar[str] = "logger-not-passed"
    TITLE: ClassVar[str] = "logger not passed"

    def _is_logger(self, node: ast.expr) -> bool:
        if isinstance(node, ast.Name):
            return node.id == "logger"
        return isinstance(node, ast.Attribute) and node.attr == "logger"

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for node in ast.walk(self.parse(path)):
                if not isinstance(node, ast.Call):
                    continue
                passed = any(keyword.arg == "logger" for keyword in node.keywords) or any(
                    self._is_logger(argument) for argument in node.args
                )
                if passed:
                    found.append(f"{self.where(path, node.lineno)} {ast.unparse(node.func)} is given a logger")
        return sorted(found)
