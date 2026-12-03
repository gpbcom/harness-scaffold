from __future__ import annotations

import ast
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import METHOD_BANNERS


class BannerOrderScanner(RuleScanner):
    """The "Internal Helpers Methods" banner comes before the "Publicly Exposed Methods" banner."""

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            for node in ast.walk(self.parse(path)):
                if not isinstance(node, ast.ClassDef):
                    continue
                span = range(node.lineno, (node.end_lineno or node.lineno) + 1)
                internal = [
                    n for n in span if lines[n - 1].strip().startswith("#") and METHOD_BANNERS[0] in lines[n - 1]
                ]
                public = [n for n in span if lines[n - 1].strip().startswith("#") and METHOD_BANNERS[1] in lines[n - 1]]
                if internal and public and public[0] < internal[0]:
                    found.append(f"{self.where(path, public[0])} {node.name} puts Public before Internal")
        return sorted(found)
