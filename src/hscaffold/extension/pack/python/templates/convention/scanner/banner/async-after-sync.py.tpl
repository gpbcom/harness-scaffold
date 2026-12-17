from __future__ import annotations

import ast
from typing import ClassVar, Dict, List, Tuple

from tests.convention.base.scanner import RuleScanner


class AsyncAfterSyncScanner(RuleScanner):
    """Async methods are declared after the sync methods, within each banner section of a class.

    A class with no banner, such as a test class, is one section.
    """

    RULE: ClassVar[str] = "async-after-sync"
    TITLE: ClassVar[str] = "async after sync"
    METHOD_BANNERS: ClassVar[Tuple[str, ...]] = ("Internal Helpers Methods", "Publicly Exposed Methods")

    def _section(self, lines: List[str], owner: ast.ClassDef, line: int) -> str:
        section = ""
        for number in range(owner.lineno, line):
            text = lines[number - 1]
            for name in self.METHOD_BANNERS:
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
