from __future__ import annotations

import ast
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

from tests.convention.base.scanner import RuleScanner


class LoggerArgumentScanner(RuleScanner):
    """A class that logs takes the logger as its last constructor argument and stores it itself, as the rule says.

    The base class is never given the logger: each class makes its own (``logger-not-passed``).
    """

    RULE: ClassVar[str] = "logger-argument"
    TITLE: ClassVar[str] = "logger argument"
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

    ASSIGNMENT: ClassVar[str] = "self.logger = logger if logger else getLogger(__name__)"
    ANNOTATION: ClassVar[str] = "Optional[Logger]"

    def _is_holder(self, node: ast.ClassDef) -> bool:
        if "dataclass" in {self.name_of(decorator) for decorator in node.decorator_list} or node.name.startswith("SE"):
            return True
        bases = [self.name_of(base) for base in node.bases]
        return any(base in self.DATA_HOLDER_BASES or base.endswith(("Error", "Exception")) for base in bases)

    def _reads_logger(self, node: ast.ClassDef) -> bool:
        return any(
            isinstance(child, ast.Attribute)
            and isinstance(child.ctx, ast.Load)
            and child.attr == "logger"
            and isinstance(child.value, ast.Name)
            and child.value.id == "self"
            for child in ast.walk(node)
        )

    def _init_of(self, node: ast.ClassDef) -> Optional[ast.FunctionDef]:
        return next((c for c in node.body if isinstance(c, ast.FunctionDef) and c.name == "__init__"), None)

    def _reasons(self, init: ast.FunctionDef) -> List[str]:
        args = init.args
        ordered = [a for a in args.posonlyargs + args.args if a.arg != "self"] + list(args.kwonlyargs)
        reasons: List[str] = []
        logger = next((a for a in ordered if a.arg == "logger"), None)
        if logger is None or ordered[-1] is not logger:
            reasons.append("the logger must be the last parameter of __init__")
        else:
            annotation = ast.unparse(logger.annotation) if logger.annotation is not None else ""
            if annotation != self.ANNOTATION:
                reasons.append(f"the logger must be annotated {self.ANNOTATION}")
        stores = any(isinstance(c, ast.Assign) and ast.unparse(c) == self.ASSIGNMENT for c in ast.walk(init))
        if not stores:
            reasons.append(f"__init__ must contain {self.ASSIGNMENT!r}")
        return reasons

    def breaches(self) -> List[str]:
        classes: List[Tuple[str, ast.ClassDef]] = []
        for path in self.source_files():
            classes.extend(
                (self.relative(path), node) for node in ast.walk(self.parse(path)) if isinstance(node, ast.ClassDef)
            )
        logging: Dict[str, bool] = {node.name: self._reads_logger(node) for _, node in classes}
        changed = True
        while changed:
            changed = False
            for _, node in classes:
                if not logging[node.name] and any(logging.get(b, False) for b in self.base_names(node)):
                    logging[node.name] = True
                    changed = True
        subclassed = {base for _, node in classes for base in self.base_names(node)}
        found: List[str] = []
        for where, node in classes:
            if not logging[node.name] or self._is_holder(node):
                continue
            init = self._init_of(node)
            if init is not None:
                reasons = self._reasons(init)
            elif self._reads_logger(node) and node.name not in subclassed:
                reasons = ["a class that logs needs a constructor that takes the logger"]
            else:
                reasons = []
            if reasons:
                found.append(f"{where}:{node.lineno} {node.name}: {' and '.join(reasons)}")
        return sorted(found)
