from __future__ import annotations

from typing import ClassVar, List

from tests.convention.base.scanner import RuleScanner


class EmDashScanner(RuleScanner):
    """No em dash is written in a Python file."""

    RULE: ClassVar[str] = "em-dash"
    TITLE: ClassVar[str] = "em dash"
    EM_DASH: ClassVar[str] = "\u2014"

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
                if self.EM_DASH in line:
                    found.append(f"{self.where(path, number)} holds an em dash")
        return sorted(found)
