from __future__ import annotations

import ast
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner


class ArgvScanner(RuleScanner):
    """Nothing in ``src/`` reads ``sys.argv``: Typer's entry reads the command line."""

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for node in ast.walk(self.parse(path)):
                if isinstance(node, ast.Attribute) and node.attr == "argv":
                    found.append(f"{self.where(path, node.lineno)} reads sys.argv")
                elif isinstance(node, ast.ImportFrom) and node.module == "sys":
                    found.extend(
                        f"{self.where(path, node.lineno)} reads sys.argv"
                        for alias in node.names
                        if alias.name == "argv"
                    )
        return sorted(found)
