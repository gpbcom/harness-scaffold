from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class EnumTestsScanner(RuleScanner):
    """Each ``enums.py`` is mirrored by a ``test_enums.py`` in the mirrored folder of ``tests/``."""

    RULE: ClassVar[str] = "enum-tests"
    TITLE: ClassVar[str] = "enum tests"

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            if path.name != "enums.py":
                continue
            mirrored = Path(*path.relative_to(self.root / self.SOURCE_FOLDER).parts[:-1])
            if not (self.root / self.TESTS_FOLDER / mirrored / "test_enums.py").is_file():
                found.append(f"{self.relative(path)} has no test_enums.py")
        return sorted(found)
