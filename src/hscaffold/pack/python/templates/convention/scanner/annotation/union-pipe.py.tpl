from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, Iterator, List

from tests.convention.base.scanner import RuleScanner


class UnionPipeScanner(RuleScanner):
    """A union is written ``Union[...]`` or ``Optional[...]``, never ``X | Y``, in an annotation or ``isinstance``."""

    RULE: ClassVar[str] = "union-pipe"
    TITLE: ClassVar[str] = "union pipe"

    TYPE_CALLS: ClassVar[FrozenSet[str]] = frozenset({"isinstance", "issubclass", "cast"})

    def _types(self, tree: ast.Module) -> Iterator[ast.expr]:
        yield from self.annotations(tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in self.TYPE_CALLS:
                yield from node.args[:1] if node.func.id == "cast" else node.args[1:]

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            for annotation in self._types(self.parse(path)):
                body = self.string_annotation(annotation)
                if any(isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr) for node in ast.walk(body)):
                    found.append(f"{self.where(path, annotation.lineno)} union written with |")
        return sorted(found)
