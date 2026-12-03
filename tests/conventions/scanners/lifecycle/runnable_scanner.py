from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.conventions.base.rule_scanner import RuleScanner


class RunnableScanner(RuleScanner):
    """A class that runs subclasses ``Runnable`` or ``AsyncRunnable``, and nothing uses ``start`` or ``stop``."""

    BASES: ClassVar[FrozenSet[str]] = frozenset({"Runnable", "AsyncRunnable"})

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path, node in self.source_classes():
            methods = {item.name for item in node.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))}
            where = f"{self.where(path, node.lineno)} {node.name}"
            if "start" in methods or "stop" in methods:
                found.append(f"{where} uses start or stop")
            if "run" in methods and not self.base_names(node) & self.BASES and node.name not in self.BASES:
                found.append(f"{where} has run but no lifecycle base class")
        return sorted(found)
