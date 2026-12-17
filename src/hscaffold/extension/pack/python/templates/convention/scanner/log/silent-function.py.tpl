from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List, Tuple

from tests.convention.base.scanner import FunctionNode, RuleScanner


class SilentFunctionScanner(RuleScanner):
    """Every function of several statements logs, but constructors, abstract ones, data holders and per-event code."""

    RULE: ClassVar[str] = "silent-function"
    TITLE: ClassVar[str] = "silent function"
    LOG_METHODS: ClassVar[FrozenSet[str]] = frozenset({"debug", "info", "warning", "error", "exception", "critical"})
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

    def _logs(self, node: FunctionNode) -> bool:
        return any(
            isinstance(child, ast.Call)
            and isinstance(child.func, ast.Attribute)
            and child.func.attr in self.LOG_METHODS
            and ast.unparse(child.func.value).endswith("logger")
            for child in ast.walk(node)
        )

    def _count(self, node: FunctionNode) -> int:
        body = node.body
        first = body[0] if body else None
        doc = (
            isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str)
        )
        return len(body) - 1 if doc else len(body)

    def _exempt(self, node: FunctionNode, holder: bool) -> bool:
        decorators = {self.name_of(decorator) for decorator in node.decorator_list}
        if holder or node.name == "__init__" or {"abstractmethod", "overload"} & decorators:
            return True
        return "Runs for every event" in (ast.get_docstring(node) or "")

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for name, node, holder in self._functions(self.parse(path).body):
                count = self._count(node)
                if count <= 1 or self._exempt(node, holder) or self._logs(node):
                    continue
                found.append(f"{self.where(path, node.lineno)} {name}: the function of {count} statements logs nothing")
        return sorted(found)
