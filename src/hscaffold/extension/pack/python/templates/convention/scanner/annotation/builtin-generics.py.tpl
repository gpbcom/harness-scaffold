from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.convention.base.scanner import RuleScanner


class BuiltinGenericsScanner(RuleScanner):
    """Generics come from ``typing`` (``List``, ``Dict``...), never ``list[str]`` or ``dict[str, int]``."""

    RULE: ClassVar[str] = "builtin-generics"
    TITLE: ClassVar[str] = "builtin generics"

    BUILTINS: ClassVar[FrozenSet[str]] = frozenset({"list", "dict", "tuple", "set", "frozenset", "type"})

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            for annotation in self.annotations(self.parse(path)):
                body = self.string_annotation(annotation)
                for node in ast.walk(body):
                    if not (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name)):
                        continue
                    if node.value.id in self.BUILTINS:
                        found.append(f"{self.where(path, annotation.lineno)} {ast.unparse(node)}")
        return sorted(found)
