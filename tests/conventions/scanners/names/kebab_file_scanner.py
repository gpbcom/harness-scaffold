from __future__ import annotations

from pathlib import Path
from typing import ClassVar, FrozenSet, List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import SKIPPED_FOLDERS, SOURCE_FOLDER, TESTS_FOLDER


class KebabFileScanner(RuleScanner):
    """A file of ``src/`` or ``tests/`` that is not Python is named in kebab-case, never with an underscore (D38).

    A third party's folder (graphify's ``.graphify/``) and the convention fixtures, which stand for Python files, are
    left out.
    """

    THIRD_PARTY_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({".graphify"})
    FIXTURES: ClassVar[str] = "tests/conventions/fixtures"

    def _scanned(self, path: Path) -> bool:
        relative = path.relative_to(self.root)
        if (SKIPPED_FOLDERS | self.THIRD_PARTY_FOLDERS) & set(relative.parts):
            return False
        return path.is_file() and path.suffix != ".py" and not relative.as_posix().startswith(self.FIXTURES)

    def breaches(self) -> List[str]:
        found: List[str] = []
        for folder in (SOURCE_FOLDER, TESTS_FOLDER):
            base = self.root / folder
            if not base.is_dir():
                continue
            for path in base.rglob("*"):
                if self._scanned(path) and "_" in path.name:
                    found.append(f"{self.relative(path)} is not Python, so its name holds no underscore")
        return sorted(found)
