from __future__ import annotations

import ast
from typing import Dict, List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import METHOD_BANNERS


class AsyncOrderScanner(RuleScanner):
    """Async methods are declared after the sync methods, within each banner section of a class.

    A class with no banner, such as a test class, is one section.
    """

    def _section(self, lines: List[str], owner: ast.ClassDef, line: int) -> str:
        section = ""
        for number in range(owner.lineno, line):
            text = lines[number - 1]
            for name in METHOD_BANNERS:
                if text.strip().startswith("#") and name in text:
                    section = name
        return section

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            for owner in ast.walk(self.parse(path)):
                if not isinstance(owner, ast.ClassDef):
                    continue
                last_async: Dict[str, str] = {}
                for item in owner.body:
                    if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        continue
                    section = self._section(lines, owner, item.lineno)
                    if isinstance(item, ast.AsyncFunctionDef):
                        last_async[section] = item.name
                    elif section in last_async:
                        method = f"{owner.name}.{item.name}"
                        found.append(
                            f"{self.where(path, item.lineno)} {method} is sync after async {last_async[section]}"
                        )
        return sorted(found)
