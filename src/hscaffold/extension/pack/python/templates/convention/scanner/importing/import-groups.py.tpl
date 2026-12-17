from __future__ import annotations

import ast
import sys
from pathlib import Path
from typing import ClassVar, List, Optional, Set

from tests.convention.base.scanner import RuleScanner


class ImportGroupsScanner(RuleScanner):
    """Every import sits under the comment of its own group: standard library, third-party, first-party.

    A source file other than an ``__init__.py`` or an exceptions file must write the comments. A test file, an
    ``__init__.py`` and an exceptions file may leave them out, and are judged only if they write one. A module of the
    standard library is standard, every package below ``src/``, ``tests`` and a relative import are first-party, the
    rest third-party.
    """

    RULE: ClassVar[str] = "import-groups"
    TITLE: ClassVar[str] = "import groups"

    STANDARD: ClassVar[str] = "# Standard library imports"
    THIRD_PARTY: ClassVar[str] = "# Third-party imports"
    FIRST_PARTY: ClassVar[str] = "# First-party imports"

    def _first_party(self) -> Set[str]:
        names = {self.TESTS_FOLDER}
        source = self.root / self.SOURCE_FOLDER
        if source.is_dir():
            names |= {entry.stem for entry in source.iterdir() if entry.is_dir() or entry.suffix == ".py"}
        return names

    def _group_of(self, node: ast.stmt) -> Optional[str]:
        if isinstance(node, ast.ImportFrom):
            if node.level:
                return self.FIRST_PARTY
            name = str(node.module).split(".")[0]
        elif isinstance(node, ast.Import):
            name = node.names[0].name.split(".")[0]
        else:
            return None
        if name == "__future__":
            return None
        if name in sys.stdlib_module_names:
            return self.STANDARD
        return self.FIRST_PARTY if name in self._first_party() else self.THIRD_PARTY

    def _comment_above(self, lines: List[str], line: int) -> Optional[str]:
        for text in reversed(lines[: line - 1]):
            if text.strip() in (self.STANDARD, self.THIRD_PARTY, self.FIRST_PARTY):
                return text.strip()
        return None

    def _must_comment(self, path: Path) -> bool:
        relative = path.relative_to(self.root).parts
        return relative[0] == self.SOURCE_FOLDER and path.name != "__init__.py" and "exception" not in relative[:-1]

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            text = path.read_text(encoding="utf-8")
            lines = text.splitlines()
            writes = {self.STANDARD, self.THIRD_PARTY, self.FIRST_PARTY} & {line.strip() for line in lines}
            if not writes and not self._must_comment(path):
                continue
            for node in ast.parse(text).body:
                group = self._group_of(node)
                if group and self._comment_above(lines, node.lineno) != group:
                    found.append(f"{self.where(path, node.lineno)} belongs under {group}")
        return sorted(found)
