from __future__ import annotations

import ast
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

from tests.convention.base.scanner import RuleScanner


class InternalHelperNamesScanner(RuleScanner):
    """Every method under the "Internal Helpers Methods" banner starts with an underscore."""

    RULE: ClassVar[str] = "internal-helper-names"
    TITLE: ClassVar[str] = "internal helper names"
    METHOD_BANNERS: ClassVar[Tuple[str, ...]] = ("Internal Helpers Methods", "Publicly Exposed Methods")

    def _banner_line(self, lines: List[str], first: int, last: int, banner: str) -> int:
        for number in range(first, last + 1):
            text = lines[number - 1].strip()
            if text.startswith("#") and banner in text:
                return number
        return 0

    def _class(self, node: ast.ClassDef, lines: List[str], path: Path) -> List[str]:
        last = node.end_lineno or node.lineno
        opening = self._banner_line(lines, node.lineno, last, self.METHOD_BANNERS[0])
        if not opening:
            return []
        closing: Optional[int] = self._banner_line(lines, opening + 1, last, self.METHOD_BANNERS[1]) or None
        found: List[str] = []
        for child in node.body:
            if not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            first = min([child.lineno] + [decorator.lineno for decorator in child.decorator_list])
            if first > opening and (closing is None or first < closing) and not child.name.startswith("_"):
                found.append(f"{self.where(path, child.lineno)} {node.name}.{child.name} is public under Internal")
        return found

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            for node in ast.walk(self.parse(path)):
                if isinstance(node, ast.ClassDef):
                    found.extend(self._class(node, lines, path))
        return sorted(found)
