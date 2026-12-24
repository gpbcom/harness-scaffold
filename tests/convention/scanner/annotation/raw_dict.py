from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.convention.base.rule import FunctionNode, RuleScanner
from tests.convention.helpers import FORCED_ANNOTATIONS


class PublicRawDictScanner(RuleScanner):
    """``public-raw-dict``: no public method of ``src/`` or ``packaging/`` returns a dictionary.

    The person's requests of 2026-12-21 and 2026-12-23: a public method returns a Pydantic model instead. Pydantic
    validators and serializers and ``FORCED_ANNOTATIONS`` are exempt, and ``tests/`` and the bootstrap harness are not
    read.
    """

    DICTIONARIES: ClassVar[FrozenSet[str]] = frozenset(
        {"Dict", "dict", "Mapping", "MutableMapping", "DefaultDict", "OrderedDict"}
    )
    EXEMPT_DECORATORS: ClassVar[FrozenSet[str]] = frozenset(
        {"field_validator", "model_validator", "field_serializer", "model_serializer"}
    )
    PACKAGING_FOLDER: ClassVar[str] = "packaging"

    def _names(self, annotation: ast.expr) -> bool:
        annotation = self.string_annotation(annotation)
        if isinstance(annotation, ast.Name):
            return annotation.id in self.DICTIONARIES
        if isinstance(annotation, ast.Attribute):
            return annotation.attr in self.DICTIONARIES
        if isinstance(annotation, ast.Subscript):
            literal = self.name_of(annotation.value) == "Literal"
            return self._names(annotation.value) or (not literal and self._names(annotation.slice))
        return any(self._names(child) for child in ast.iter_child_nodes(annotation) if isinstance(child, ast.expr))

    def _judged(self, node: FunctionNode) -> bool:
        dunder = node.name.startswith("__") and node.name.endswith("__")
        if (node.name.startswith("_") and not dunder) or node.name in FORCED_ANNOTATIONS:
            return False
        return not self.EXEMPT_DECORATORS & {self.name_of(decorator) for decorator in node.decorator_list}

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in sorted(set(self.source_files()) | set(self._files(self.PACKAGING_FOLDER))):
            classes = [node for node in ast.walk(self.parse(path)) if isinstance(node, ast.ClassDef)]
            found.extend(
                f"{self.where(path, node.lineno)} {owner.name}.{node.name} returns a dictionary: "
                f"{ast.unparse(node.returns)}"
                for owner in classes
                for node in owner.body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and self._judged(node)
                and node.returns
                and self._names(node.returns)
            )
        return sorted(found)
