from __future__ import annotations

import ast
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner


class TaskNodeScanner(RuleScanner):
    """A task graph node does its work in ``async def __call__``, never in a ``run`` method."""

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path, node in self.source_classes():
            if node.name.endswith("Node"):
                methods = {item.name for item in node.body if isinstance(item, ast.AsyncFunctionDef)}
                if "__call__" not in methods or "run" in {i.name for i in node.body if isinstance(i, ast.FunctionDef)}:
                    found.append(f"{self.where(path, node.lineno)} {node.name} has no async __call__ or has a run")
        return sorted(found)
