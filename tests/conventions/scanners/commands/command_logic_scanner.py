from __future__ import annotations

import ast
from typing import ClassVar, List, Set, Tuple, Type

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import COMMANDS_FOLDER
from tests.conventions.scanners.logs.logger_argument_scanner import LoggerArgumentScanner


class CommandLogicScanner(RuleScanner):
    """A command class holds no logic: no branch, loop, ``try``, ``with`` or comprehension, it calls a module.

    The one ``if`` it may write is the logger default that ``logger-argument`` requires word for word
    (``LoggerArgumentScanner.ASSIGNMENT``): a command class that logs could otherwise pass neither rule (L-60).
    """

    LOGIC: ClassVar[Tuple[Type[ast.AST], ...]] = (
        ast.If,
        ast.IfExp,
        ast.For,
        ast.AsyncFor,
        ast.While,
        ast.Try,
        ast.With,
        ast.AsyncWith,
        ast.Match,
        ast.ListComp,
        ast.SetComp,
        ast.DictComp,
        ast.GeneratorExp,
    )

    def _logger_defaults(self, node: ast.AST) -> Set[int]:
        return {
            id(item.value)
            for item in ast.walk(node)
            if isinstance(item, ast.Assign) and ast.unparse(item) == LoggerArgumentScanner.ASSIGNMENT
        }

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            if not self.relative(path).startswith(f"{COMMANDS_FOLDER}/"):
                continue
            for node in self.functions(self.parse(path)):
                allowed = self._logger_defaults(node) if node.name == "__init__" else set()
                logic = [item for item in ast.walk(node) if isinstance(item, self.LOGIC) and id(item) not in allowed]
                if logic:
                    first = min(logic, key=lambda item: getattr(item, "lineno", 0))
                    line = getattr(first, "lineno", node.lineno)
                    found.append(f"{self.where(path, line)} {node.name} holds logic: {type(first).__name__}")
        return sorted(found)
