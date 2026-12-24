from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.convention.base.rule import RuleScanner


class TaskNodeScanner(RuleScanner):
    """A subclass of ``TaskNode`` does its work in ``async def __call__``, never in a ``run`` method.

    A class only named like a node, such as the Pydantic model ``UserNode`` of a GitHub answer, is no task graph node.
    """

    ROOTS: ClassVar[FrozenSet[str]] = frozenset({"TaskNode"})

    def breaches(self) -> List[str]:
        classes = self.source_classes()
        nodes = self.derived(classes, self.ROOTS)
        found: List[str] = []
        for path, node in classes:
            if (path, node.name) not in nodes:
                continue
            methods = {item.name for item in node.body if isinstance(item, ast.AsyncFunctionDef)}
            if "__call__" not in methods or "run" in {i.name for i in node.body if isinstance(i, ast.FunctionDef)}:
                found.append(f"{self.where(path, node.lineno)} {node.name} has no async __call__ or has a run")
        return sorted(found)
