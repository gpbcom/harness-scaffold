from __future__ import annotations

from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner
from tests.convention.scanner.enumeration.enum_placement import EnumPlacementScanner


class EnumUniqueScanner(RuleScanner):
    """Every enum carries ``@unique``."""

    RULE: ClassVar[str] = "enum-unique"
    TITLE: ClassVar[str] = "unique enums"

    def breaches(self) -> List[str]:
        classes = self.source_classes()
        enums = self.derived([node for _, node in classes], EnumPlacementScanner.ENUM_BASES)
        return sorted(
            f"{self.where(path, node.lineno)} {node.name} lacks @unique"
            for path, node in classes
            if node.name in enums and "unique" not in {self.name_of(item) for item in node.decorator_list}
        )
