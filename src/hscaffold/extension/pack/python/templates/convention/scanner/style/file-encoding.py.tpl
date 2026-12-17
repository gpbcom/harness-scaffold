from __future__ import annotations

import ast
from typing import ClassVar, FrozenSet, List

from tests.convention.base.scanner import RuleScanner


class FileEncodingScanner(RuleScanner):
    """Text files are opened with ``encoding="utf-8"``: ``open``, ``read_text``, ``write_text``."""

    RULE: ClassVar[str] = "file-encoding"
    TITLE: ClassVar[str] = "file encoding"

    TEXT_CALLS: ClassVar[FrozenSet[str]] = frozenset({"open", "read_text", "write_text"})

    def _binary(self, node: ast.Call) -> bool:
        modes = [arg for arg in node.args[1:2]] + [kw.value for kw in node.keywords if kw.arg == "mode"]
        return any(isinstance(mode, ast.Constant) and "b" in str(mode.value) for mode in modes)

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            for node in ast.walk(self.parse(path)):
                if not isinstance(node, ast.Call) or self.name_of(node.func) not in self.TEXT_CALLS:
                    continue
                if not any(keyword.arg == "encoding" for keyword in node.keywords) and not self._binary(node):
                    found.append(f"{self.where(path, node.lineno)} {self.name_of(node.func)} has no encoding")
        return sorted(found)
