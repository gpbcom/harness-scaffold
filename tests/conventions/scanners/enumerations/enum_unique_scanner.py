from __future__ import annotations

from typing import List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.scanners.enumerations.enum_placement_scanner import EnumPlacementScanner


class EnumUniqueScanner(RuleScanner):
    """Every enum carries ``@unique``."""

    def breaches(self) -> List[str]:
        classes = self.source_classes()
        enums = self.derived([node for _, node in classes], EnumPlacementScanner.ENUM_BASES)
        return sorted(
            f"{self.where(path, node.lineno)} {node.name} lacks @unique"
            for path, node in classes
            if node.name in enums and "unique" not in {self.name_of(item) for item in node.decorator_list}
        )
