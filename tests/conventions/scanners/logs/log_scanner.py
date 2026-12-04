from __future__ import annotations

import ast
from abc import ABC
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Set, Tuple, Union

from tests.conventions.base.rule_scanner import FunctionNode, RuleScanner
from tests.conventions.helpers import SOURCE_FOLDER


class LogScanner(RuleScanner, ABC):
    """The base of the logging rules: log-call and data-holder detection, over the source files.

    Tests and ``models/`` are left out: a model raises and never logs, which ``layer-imports`` enforces.
    """

    LOG_METHODS: ClassVar[FrozenSet[str]] = frozenset({"debug", "info", "warning", "error", "exception", "critical"})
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

    def is_log_call(self, node: ast.AST, methods: FrozenSet[str]) -> bool:
        return (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in methods
            and ast.unparse(node.func.value).endswith("logger")
        )

    def has_log_call(self, node: ast.AST, methods: FrozenSet[str]) -> bool:
        return any(self.is_log_call(child, methods) for child in ast.walk(node))

    def decorator_names(self, node: Union[FunctionNode, ast.ClassDef]) -> Set[str]:
        return {self.name_of(decorator) for decorator in node.decorator_list}

    def is_data_holder(self, node: ast.ClassDef) -> bool:
        if "dataclass" in self.decorator_names(node) or node.name.startswith("SE"):
            return True
        bases = [self.name_of(base) for base in node.bases]
        return any(base in self.DATA_HOLDER_BASES or base.endswith(("Error", "Exception")) for base in bases)

    def class_functions(
        self, body: List[ast.stmt], prefix: str = "", holder: bool = False
    ) -> List[Tuple[str, FunctionNode, bool]]:
        found: List[Tuple[str, FunctionNode, bool]] = []
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                found.append((f"{prefix}{node.name}", node, holder))
            elif isinstance(node, ast.ClassDef):
                found.extend(self.class_functions(node.body, f"{prefix}{node.name}.", self.is_data_holder(node)))
        return found

    def scanned_files(self) -> List[Path]:
        models = self.root / SOURCE_FOLDER / "models"
        return [path for path in self.source_files() if not path.is_relative_to(models)]
