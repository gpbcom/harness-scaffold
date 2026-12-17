from __future__ import annotations

from typing import ClassVar, Dict, List

from tests.convention.base.scanner import RuleScanner


class EnumFolderScanner(RuleScanner):
    """No folder is named ``enums``."""

    RULE: ClassVar[str] = "enum-folder"
    TITLE: ClassVar[str] = "enum folder"

    def breaches(self) -> List[str]:
        found: Dict[str, str] = {}
        for path in self.all_files():
            if "enums" in path.relative_to(self.root).parts[:-1]:
                found.setdefault(self.relative(path.parent), self.relative(path))
        return sorted(f"{name} sits in a folder named enums: {folder}" for folder, name in found.items())
