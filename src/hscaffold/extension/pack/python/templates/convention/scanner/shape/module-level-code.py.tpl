from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.convention.base.scanner import RuleScanner


class ModuleLevelCodeScanner(RuleScanner):
    """Nothing sits at module level of a source file but its docstring, imports, classes, ``__all__`` and TypeVars.

    A type variable is ``NameT = TypeVar(...)``, ``TypeVarTuple(...)`` or ``ParamSpec(...)``: Python 3.11 has no other
    way to write a generic class.
    """

    RULE: ClassVar[str] = "module-level-code"
    TITLE: ClassVar[str] = "module-level code"

    TYPE_VARIABLES: ClassVar[FrozenSet[str]] = frozenset({"TypeVar", "TypeVarTuple", "ParamSpec"})

    def _is_import(self, node: ast.stmt) -> bool:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            return True
        return (
            isinstance(node, ast.If)
            and ast.unparse(node.test) in ("TYPE_CHECKING", "typing.TYPE_CHECKING")
            and not node.orelse
            and all(isinstance(item, (ast.Import, ast.ImportFrom)) for item in node.body)
        )

    def _is_all(self, node: ast.stmt) -> bool:
        if isinstance(node, ast.Assign):
            return ast.unparse(node.targets[0]) == "__all__"
        return isinstance(node, ast.AnnAssign) and ast.unparse(node.target) == "__all__"

    def _is_type_variable(self, node: ast.stmt) -> bool:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1 or not isinstance(node.value, ast.Call):
            return False
        target, call = node.targets[0], node.value
        named = isinstance(target, ast.Name) and target.id.endswith("T")
        return named and ast.unparse(call.func).split(".")[-1] in self.TYPE_VARIABLES

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for index, node in enumerate(self.parse(path).body):
                docstring = index == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                if docstring or self._is_import(node) or isinstance(node, ast.ClassDef) or self._is_all(node):
                    continue
                if self._is_type_variable(node):
                    continue
                found.append(f"{self.where(path, node.lineno)} {type(node).__name__} at module level")
        return sorted(found)
