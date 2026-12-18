from __future__ import annotations

from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class PytestFilesScanner(RuleScanner):
    """A ``test_*.py`` file holds one ``Test<Subject>`` class, and ``tests/`` has no ``__init__.py``."""

    RULE: ClassVar[str] = "pytest-files"
    TITLE: ClassVar[str] = "pytest files"

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.test_files():
            if path.name == "__init__.py":
                found.append(f"{self.relative(path)} is an __init__.py in tests")
            elif path.name.startswith("test_"):
                classes = self.top_classes(path)
                if len(classes) != 1 or not classes[0].name.startswith("Test"):
                    found.append(f"{self.relative(path)} does not hold exactly one Test class")
        return sorted(found)
