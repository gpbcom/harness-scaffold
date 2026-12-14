from __future__ import annotations

import ast
from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class MissingDocstringScanner(RuleScanner):
    """Every class and method of ``src/`` has a docstring, the private ones included."""

    RULE: ClassVar[str] = "missing-docstring"
    TITLE: ClassVar[str] = "missing docstring"

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for node in ast.walk(self.parse(path)):
                if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                overload = "overload" in {self.name_of(item) for item in node.decorator_list}
                if ast.get_docstring(node, clean=False) is None and not overload:
                    found.append(f"{self.where(path, node.lineno)} {node.name} has no docstring")
        return sorted(found)
