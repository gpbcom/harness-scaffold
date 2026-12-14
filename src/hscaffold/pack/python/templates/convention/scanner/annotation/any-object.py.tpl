from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.convention.base.scanner import RuleScanner


class AnyObjectScanner(RuleScanner):
    """``Any`` and ``object`` are never written in a type annotation, but the forced ones."""

    RULE: ClassVar[str] = "any-object"
    TITLE: ClassVar[str] = "any or object"

    BANNED: ClassVar[FrozenSet[str]] = frozenset({"Any", "object"})

    def _names(self, annotation: ast.expr) -> bool:
        annotation = self.string_annotation(annotation)
        if isinstance(annotation, ast.Name):
            return annotation.id in self.BANNED
        if isinstance(annotation, ast.Attribute):
            return annotation.attr in self.BANNED
        if isinstance(annotation, ast.Subscript):
            literal = self.name_of(annotation.value) == "Literal"
            return self._names(annotation.value) or (not literal and self._names(annotation.slice))
        return any(self._names(child) for child in ast.iter_child_nodes(annotation) if isinstance(child, ast.expr))

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            tree = self.parse(path)
            forced = [node for node in self.functions(tree) if node.name in self.FORCED_ANNOTATIONS]
            skipped = {id(item) for node in forced for item in self.signature_annotations(node)}
            found.extend(
                f"{self.where(path, annotation.lineno)} {ast.unparse(annotation)}"
                for annotation in self.annotations(tree)
                if id(annotation) not in skipped and self._names(annotation)
            )
        return sorted(found)
