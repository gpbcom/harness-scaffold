from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.conventions.base.rule_scanner import RuleScanner


class RunnableFactoryScanner(RuleScanner):
    """A runnable of ``src/`` is built only in a ``factories/`` package, never by a direct call elsewhere."""

    ROOTS: ClassVar[FrozenSet[str]] = frozenset({"Runnable", "AsyncRunnable"})
    FACTORIES: ClassVar[str] = "factories"

    def breaches(self) -> List[str]:
        classes = [node for _, node in self.source_classes()]
        runnables = self.derived(classes, self.ROOTS)
        found: List[str] = []
        for path in self.source_files():
            if self.FACTORIES in path.relative_to(self.root).parts:
                continue
            for node in ast.walk(self.parse(path)):
                if isinstance(node, ast.Call) and self.name_of(node.func) in runnables:
                    name = self.name_of(node.func)
                    found.append(f"{self.where(path, node.lineno)} builds the runnable {name} outside a factory")
        return sorted(found)
