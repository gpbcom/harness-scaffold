from __future__ import annotations

from typing import ClassVar, FrozenSet, List

from tests.convention.base.scanner import RuleScanner


class EnumPlacementScanner(RuleScanner):
    """An enum is defined in the ``enums.py`` of its folder and nowhere else."""

    RULE: ClassVar[str] = "enum-placement"
    TITLE: ClassVar[str] = "enum placement"

    ENUM_BASES: ClassVar[FrozenSet[str]] = frozenset({"Enum", "StrEnum", "IntEnum", "Flag", "IntFlag"})

    def breaches(self) -> List[str]:
        classes = self.source_classes()
        enums = self.derived([node for _, node in classes], self.ENUM_BASES)
        return sorted(
            f"{self.where(path, node.lineno)} {node.name} is an enum outside enums.py"
            for path, node in classes
            if node.name in enums and path.name != "enums.py"
        )
