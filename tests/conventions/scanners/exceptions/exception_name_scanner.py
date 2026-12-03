from __future__ import annotations

from typing import ClassVar, FrozenSet, List

from tests.conventions.base.rule_scanner import RuleScanner


class ExceptionNameScanner(RuleScanner):
    """Every exception class starts with ``SE``."""

    ROOT_EXCEPTIONS: ClassVar[FrozenSet[str]] = frozenset({"Exception", "BaseException"})

    def breaches(self) -> List[str]:
        classes = self.source_classes()
        names = self.derived([node for _, node in classes], self.ROOT_EXCEPTIONS)
        return sorted(
            f"{self.where(path, node.lineno)} {node.name} does not start with SE"
            for path, node in classes
            if node.name in names and not node.name.startswith("SE")
        )
