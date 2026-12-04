from __future__ import annotations

import ast
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.scanners.enumerations.enum_placement_scanner import EnumPlacementScanner


class KebabValueScanner(RuleScanner):
    """An enum value of ``src/`` is data, so it is written in kebab-case, never with an underscore (D38)."""

    def breaches(self) -> List[str]:
        classes = self.source_classes()
        enums = self.derived([node for _, node in classes], EnumPlacementScanner.ENUM_BASES)
        found: List[str] = []
        for path, node in classes:
            if node.name not in enums:
                continue
            for item in node.body:
                if not isinstance(item, ast.Assign) or not isinstance(item.value, ast.Constant):
                    continue
                value = item.value.value
                if isinstance(value, str) and "_" in value:
                    found.append(f"{self.where(path, item.lineno)} the enum value {value!r} holds an underscore")
        return sorted(found)
