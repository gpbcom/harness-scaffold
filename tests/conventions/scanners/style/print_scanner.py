from __future__ import annotations

import ast
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner


class PrintScanner(RuleScanner):
    """Nothing in ``src/`` uses ``print``: the engine reports through its logs and its terminal kit."""

    def breaches(self) -> List[str]:
        return sorted(
            f"{self.where(path, node.lineno)} calls print"
            for path in self.source_files()
            for node in ast.walk(self.parse(path))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print"
        )
