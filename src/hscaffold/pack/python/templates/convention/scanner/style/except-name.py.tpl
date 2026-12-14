from __future__ import annotations

import ast
from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class ExceptNameScanner(RuleScanner):
    """A caught exception is named ``error``."""

    RULE: ClassVar[str] = "except-name"
    TITLE: ClassVar[str] = "except name"

    def breaches(self) -> List[str]:
        return sorted(
            f"{self.where(path, node.lineno)} caught exception is named {node.name}"
            for path in self.all_files()
            for node in ast.walk(self.parse(path))
            if isinstance(node, ast.ExceptHandler) and node.name not in (None, "error")
        )
