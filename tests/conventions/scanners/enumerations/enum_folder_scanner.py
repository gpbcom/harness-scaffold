from __future__ import annotations

from typing import List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import SKIPPED_FOLDERS


class EnumFolderScanner(RuleScanner):
    """No folder is named ``enums``."""

    def breaches(self) -> List[str]:
        found = {
            self.relative(path.parent)
            for path in self.all_files()
            if "enums" in path.relative_to(self.root).parts[:-1] and not SKIPPED_FOLDERS & set(path.parts)
        }
        return sorted(f"{folder} is a folder named enums" for folder in found)
