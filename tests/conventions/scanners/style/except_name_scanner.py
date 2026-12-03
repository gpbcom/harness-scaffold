from __future__ import annotations

import ast
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner


class ExceptNameScanner(RuleScanner):
    """A caught exception is named ``error``."""

    def breaches(self) -> List[str]:
        return sorted(
            f"{self.where(path, node.lineno)} caught exception is named {node.name}"
            for path in self.all_files()
            for node in ast.walk(self.parse(path))
            if isinstance(node, ast.ExceptHandler) and node.name not in (None, "error")
        )
