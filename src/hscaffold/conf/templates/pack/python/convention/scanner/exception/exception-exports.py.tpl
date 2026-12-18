from __future__ import annotations

import ast
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

from tests.convention.base.scanner import RuleScanner
from tests.convention.scanner.exception.exception_names import ExceptionNamesScanner


class ExceptionExportsScanner(RuleScanner):
    """An ``exception/__init__.py`` re-exports every exception below it through a sorted ``__all__``."""

    RULE: ClassVar[str] = "exception-exports"
    TITLE: ClassVar[str] = "exception exports"

    def _exported(self, init: Path) -> Optional[List[str]]:
        if not init.is_file():
            return None
        for node in self.parse(init).body:
            if not (isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "__all__"):
                continue
            if isinstance(node.value, ast.List):
                return [str(item.value) for item in node.value.elts if isinstance(item, ast.Constant)]
        return None

    def breaches(self) -> List[str]:
        classes = self.source_classes()
        names = self.derived([node for _, node in classes], ExceptionNamesScanner.ROOT_EXCEPTIONS)
        defined: Dict[Path, List[str]] = {}
        for path, node in classes:
            if node.name in names:
                for folder in path.parents:
                    if folder.name in ("exception", "exceptions"):
                        defined.setdefault(folder, []).append(node.name)
        found: List[str] = []
        for folder in sorted(defined):
            exported = self._exported(folder / "__init__.py")
            where = self.relative(folder / "__init__.py")
            if exported is None:
                found.append(f"{where} has no __all__ list")
                continue
            if exported != sorted(exported):
                found.append(f"{where} has an unsorted __all__")
            found.extend(f"{where} does not export {name}" for name in sorted(defined[folder]) if name not in exported)
        return found
