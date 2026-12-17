from __future__ import annotations

import ast
from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class PrintCallScanner(RuleScanner):
    """Nothing in ``src/`` uses ``print``."""

    RULE: ClassVar[str] = "print-call"
    TITLE: ClassVar[str] = "print call"

    def breaches(self) -> List[str]:
        return sorted(
            f"{self.where(path, node.lineno)} calls print"
            for path in self.source_files()
            for node in ast.walk(self.parse(path))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print"
        )
