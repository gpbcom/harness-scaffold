from __future__ import annotations

import ast
from typing import List

from tests.conventions.scanners.logs.log_scanner import LogScanner


class LazyLogScanner(LogScanner):
    """A log call uses lazy ``%s`` arguments, never an f-string, ``.format`` or a concatenation."""

    def _eager(self, message: ast.expr) -> bool:
        if isinstance(message, ast.JoinedStr):
            return True
        if isinstance(message, ast.BinOp) and isinstance(message.op, (ast.Mod, ast.Add)):
            return True
        return (
            isinstance(message, ast.Call) and isinstance(message.func, ast.Attribute) and message.func.attr == "format"
        )

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.scanned_files():
            for node in ast.walk(self.parse(path)):
                if not (isinstance(node, ast.Call) and node.args and self.is_log_call(node, self.LOG_METHODS)):
                    continue
                if self._eager(node.args[0]):
                    found.append(f"{self.where(path, node.lineno)} the log message is not lazy")
        return sorted(found)
