from __future__ import annotations

import ast
from typing import ClassVar, Dict, List, Optional, Tuple

from tests.conventions.scanners.logs.log_scanner import LogScanner


class LoggerArgumentScanner(LogScanner):
    """A class that logs takes the logger as its last constructor argument, annotated and defaulted as the rule says."""

    ASSIGNMENT: ClassVar[str] = "self.logger = logger if logger else getLogger(__name__)"
    ANNOTATION: ClassVar[str] = "Optional[Logger]"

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
        stores = any(
            (isinstance(c, ast.Assign) and ast.unparse(c) == self.ASSIGNMENT)
            or (
                isinstance(c, ast.Call)
                and isinstance(c.func, ast.Attribute)
                and c.func.attr == "__init__"
                and ast.unparse(c.func.value) == "super()"
                and bool(c.args or c.keywords)
                and ast.unparse(c.keywords[-1].value if c.keywords else c.args[-1]) == "logger"
            )
            for c in ast.walk(init)
        )
        if not stores:
            reasons.append(f"__init__ must contain {self.ASSIGNMENT!r} or pass logger last to super().__init__")
        return reasons

    def breaches(self) -> List[str]:
        classes: List[Tuple[str, ast.ClassDef]] = []
        for path in self.scanned_files():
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
            if not logging[node.name] or self.is_data_holder(node):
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
