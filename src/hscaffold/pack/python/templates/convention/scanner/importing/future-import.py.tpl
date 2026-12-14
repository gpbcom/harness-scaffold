from __future__ import annotations

import ast
from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class FutureImportScanner(RuleScanner):
    """``from __future__ import annotations`` comes first in every non-empty file, after the module docstring."""

    RULE: ClassVar[str] = "future-import"
    TITLE: ClassVar[str] = "future import"

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            body = self.parse(path).body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                body = body[1:]
            first = body[0] if body else None
            ok = first is None or (
                isinstance(first, ast.ImportFrom)
                and first.module == "__future__"
                and [alias.name for alias in first.names] == ["annotations"]
            )
            if not ok:
                found.append(f"{self.relative(path)} does not open with the __future__ import")
        return sorted(found)
