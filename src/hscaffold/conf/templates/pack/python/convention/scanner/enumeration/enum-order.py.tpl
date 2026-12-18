from __future__ import annotations

from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class EnumOrderScanner(RuleScanner):
    """The classes of an ``enums.py`` are sorted by name."""

    RULE: ClassVar[str] = "enum-order"
    TITLE: ClassVar[str] = "enum order"

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            if path.name == "enums.py":
                names = [node.name for node in self.top_classes(path)]
                if names != sorted(names):
                    found.append(f"{self.relative(path)} is not sorted by name")
        return sorted(found)
