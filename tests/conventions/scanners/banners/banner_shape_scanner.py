from __future__ import annotations

from typing import ClassVar, List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import METHOD_BANNERS


class BannerShapeScanner(RuleScanner):
    """A method banner is SimpleERP's box: its name between ``#`` and ``#``, a line of 28 ``#`` above and below."""

    RULE: ClassVar[str] = "#" * 28

    def _boxed(self, lines: List[str], index: int, banner: str) -> bool:
        line = lines[index]
        indent = line[: len(line) - len(line.lstrip())]
        if line != f"{indent}# {banner} #" or index == 0 or index + 1 >= len(lines):
            return False
        return lines[index - 1] == f"{indent}{self.RULE}" and lines[index + 1] == f"{indent}{self.RULE}"

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            for index, line in enumerate(lines):
                banner = next((name for name in METHOD_BANNERS if name in line), None)
                if banner is None or not line.strip().startswith("#") or self._boxed(lines, index, banner):
                    continue
                found.append(f"{self.where(path, index + 1)} the {banner} banner is not boxed in 28 #")
        return sorted(found)
