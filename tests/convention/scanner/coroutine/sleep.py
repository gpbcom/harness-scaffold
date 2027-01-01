from __future__ import annotations

import ast
from typing import ClassVar, Iterator, List, Sequence

from tests.convention.base.rule import RuleScanner
from tests.convention.scanner.call.target import CallTarget


class AsyncSleepScanner(RuleScanner):
    """No ``time.sleep`` inside an ``async def`` of ``src/hscaffold/`` or ``packaging/``: it blocks the event loop.

    A call belongs to its nearest enclosing function, so a sync ``def`` or a ``lambda`` nested in an ``async def`` may
    sleep, as the code a thread runs does.
    """

    BLOCKING: ClassVar[str] = "time.sleep"

    def _own_calls(self, nodes: Sequence[ast.AST]) -> Iterator[ast.Call]:
        """Yield the calls of these nodes, without entering a nested function."""
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                continue
            if isinstance(node, ast.Call):
                yield node
            yield from self._own_calls(list(ast.iter_child_nodes(node)))

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in [*self.source_files(), *self.packaging_files()]:
            tree = self.parse(path)
            target = CallTarget(tree)
            for function in self.functions(tree):
                if not isinstance(function, ast.AsyncFunctionDef):
                    continue
                for call in self._own_calls(function.body):
                    if target.dotted(call) == self.BLOCKING:
                        where = self.where(path, call.lineno)
                        found.append(f"{where} {function.name} blocks the event loop with time.sleep")
        return sorted(found)
