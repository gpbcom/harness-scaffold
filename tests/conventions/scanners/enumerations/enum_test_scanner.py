from __future__ import annotations

from pathlib import Path
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import SOURCE_FOLDER


class EnumTestScanner(RuleScanner):
    """Each ``enums.py`` is mirrored by a ``test_enums.py`` in the mirrored folder of ``tests/``."""

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            if path.name != "enums.py":
                continue
            mirrored = Path(*path.relative_to(self.root / SOURCE_FOLDER).parts[:-1])
            if not (self.root / "tests" / mirrored / "test_enums.py").is_file():
                found.append(f"{self.relative(path)} has no test_enums.py")
        return sorted(found)
