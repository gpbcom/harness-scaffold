from __future__ import annotations

from typing import List, Optional

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import METHOD_BANNERS


class BannerNameScanner(RuleScanner):
    """The two method banners are the only banners: a boxed comment with any other name is a breach."""

    def _ruler(self, line: str) -> bool:
        stripped = line.strip()
        return len(stripped) >= 3 and set(stripped) == {"#"}

    def _boxed_name(self, lines: List[str], index: int) -> Optional[str]:
        stripped = lines[index].strip()
        name = stripped.strip("#").strip()
        if not (stripped.startswith("#") and stripped.endswith("#") and name) or index == 0:
            return None
        if index + 1 >= len(lines) or not (self._ruler(lines[index - 1]) and self._ruler(lines[index + 1])):
            return None
        return name

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            for index in range(len(lines)):
                name = self._boxed_name(lines, index)
                if name is None or name in METHOD_BANNERS:
                    continue
                found.append(f"{self.where(path, index + 1)} the {name} banner is not one of the two method banners")
        return sorted(found)
