from __future__ import annotations

import ast
from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class ImportPlacementScanner(RuleScanner):
    """Imports are absolute, at the top of the file, never inside a function."""

    RULE: ClassVar[str] = "import-placement"
    TITLE: ClassVar[str] = "import placement"

    def _top(self, tree: ast.Module) -> List[ast.stmt]:
        top: List[ast.stmt] = []
        for node in tree.body:
            top.append(node)
            if isinstance(node, ast.If) and ast.unparse(node.test) in ("TYPE_CHECKING", "typing.TYPE_CHECKING"):
                top.extend(node.body)
        return top

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            tree = self.parse(path)
            top = {id(node) for node in self._top(tree)}
            for node in ast.walk(tree):
                if not isinstance(node, (ast.Import, ast.ImportFrom)):
                    continue
                if id(node) not in top:
                    found.append(f"{self.where(path, node.lineno)} import is not at the top of the file")
                elif isinstance(node, ast.ImportFrom) and node.level:
                    found.append(f"{self.where(path, node.lineno)} import is relative")
        return sorted(found)
