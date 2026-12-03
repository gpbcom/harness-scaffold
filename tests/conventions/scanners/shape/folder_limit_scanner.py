from __future__ import annotations

from collections import Counter
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import FOLDER_LIMIT, FOLDER_LIMIT_IGNORES


class FolderLimitScanner(RuleScanner):
    """Never more than five Python files in one folder, ``__init__.py`` and ``conftest.py`` left out."""

    def breaches(self) -> List[str]:
        counts = Counter(
            self.relative(path.parent) for path in self.all_files() if path.name not in FOLDER_LIMIT_IGNORES
        )
        return sorted(f"{folder} holds {count} files" for folder, count in counts.items() if count > FOLDER_LIMIT)
