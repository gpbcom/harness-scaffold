from __future__ import annotations

import ast
from typing import Dict, List, Optional


class CallTarget:
    """The dotted name each call of one module resolves to, through the module's imports."""

    def __init__(self, tree: ast.Module) -> None:
        self.bindings: Dict[str, str] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    self.bindings[alias.asname or root] = alias.name if alias.asname else root
            elif isinstance(node, ast.ImportFrom) and not node.level:
                for alias in node.names:
                    self.bindings[alias.asname or alias.name] = f"{node.module}.{alias.name}"

    def dotted(self, call: ast.Call) -> Optional[str]:
        attributes: List[str] = []
        expression = call.func
        while isinstance(expression, ast.Attribute):
            attributes.append(expression.attr)
            expression = expression.value
        if not isinstance(expression, ast.Name) or expression.id not in self.bindings:
            return None
        return ".".join([self.bindings[expression.id], *reversed(attributes)])
