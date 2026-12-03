from __future__ import annotations

import ast
from typing import ClassVar, List, Tuple, Type

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import COMMANDS_FOLDER


class CommandLogicScanner(RuleScanner):
    """A command class holds no logic: no branch, loop, ``try``, ``with`` or comprehension, it calls a module."""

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

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            if not self.relative(path).startswith(f"{COMMANDS_FOLDER}/"):
                continue
            for node in self.functions(self.parse(path)):
                logic = [item for item in ast.walk(node) if isinstance(item, self.LOGIC)]
                if logic:
                    first = min(logic, key=lambda item: getattr(item, "lineno", 0))
                    line = getattr(first, "lineno", node.lineno)
                    found.append(f"{self.where(path, line)} {node.name} holds logic: {type(first).__name__}")
        return sorted(found)
