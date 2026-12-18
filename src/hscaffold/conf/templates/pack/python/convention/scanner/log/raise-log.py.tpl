from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List, Tuple

from tests.convention.base.scanner import FunctionNode, RuleScanner


class RaiseLogScanner(RuleScanner):
    """A failure path logs at ERROR just before it raises, but ``raise self._unsupported(...)`` and abstract methods."""

    RULE: ClassVar[str] = "raise-log"
    TITLE: ClassVar[str] = "raise log"
    ERROR_METHODS: ClassVar[FrozenSet[str]] = frozenset({"error", "exception", "critical"})
    DATA_HOLDER_BASES: ClassVar[FrozenSet[str]] = frozenset(
        {
            "NamedTuple",
            "TypedDict",
            "Protocol",
            "Enum",
            "StrEnum",
            "IntEnum",
            "BaseModel",
            "RootModel",
            "Exception",
            "BaseException",
        }
    )

    BLOCK_FIELDS: ClassVar[Tuple[str, ...]] = ("body", "orelse", "finalbody")
    NESTED_FIELDS: ClassVar[Tuple[str, ...]] = ("handlers", "cases")

    def _is_holder(self, node: ast.ClassDef) -> bool:
        if "dataclass" in {self.name_of(decorator) for decorator in node.decorator_list} or node.name.startswith("SE"):
            return True
        bases = [self.name_of(base) for base in node.bases]
        return any(base in self.DATA_HOLDER_BASES or base.endswith(("Error", "Exception")) for base in bases)

    def _functions(
        self, body: List[ast.stmt], prefix: str = "", holder: bool = False
    ) -> List[Tuple[str, FunctionNode, bool]]:
        found: List[Tuple[str, FunctionNode, bool]] = []
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                found.append((f"{prefix}{node.name}", node, holder))
            elif isinstance(node, ast.ClassDef):
                found.extend(self._functions(node.body, f"{prefix}{node.name}.", self._is_holder(node)))
        return found

    def _is_error_log(self, node: ast.AST) -> bool:
        return (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in self.ERROR_METHODS
            and ast.unparse(node.func.value).endswith("logger")
        )

    def _blocks(self, node: ast.stmt) -> List[List[ast.stmt]]:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return []
        blocks: List[List[ast.stmt]] = []
        for field in self.BLOCK_FIELDS:
            block = getattr(node, field, None)
            if isinstance(block, list):
                blocks.append(block)
        for field in self.NESTED_FIELDS:
            blocks.extend(item.body for item in getattr(node, field, None) or [])
        return blocks

    def _unlogged(self, block: List[ast.stmt]) -> List[ast.Raise]:
        found: List[ast.Raise] = []
        logged = False
        for statement in block:
            if isinstance(statement, ast.Raise):
                helper = isinstance(statement.exc, ast.Call) and self.name_of(statement.exc.func) == "_unsupported"
                if not logged and not helper:
                    found.append(statement)
            elif isinstance(statement, ast.Expr) and self._is_error_log(statement.value):
                logged = True
            for nested in self._blocks(statement):
                found.extend(self._unlogged(nested))
        return found

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for name, node, holder in self._functions(self.parse(path).body):
                if holder or "abstractmethod" in {self.name_of(decorator) for decorator in node.decorator_list}:
                    continue
                found.extend(
                    f"{self.where(path, raised.lineno)} {name}: the raise has no ERROR log before it"
                    for raised in self._unlogged(node.body)
                )
        return sorted(found)
