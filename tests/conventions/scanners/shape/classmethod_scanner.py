from __future__ import annotations

import ast
from typing import List

from tests.conventions.base.rule_scanner import RuleScanner


class ClassmethodScanner(RuleScanner):
    """No method of ``src/`` is a ``@classmethod`` (D37).

    A constructor is a plain ``__init__``, and a Pydantic validator is written without ``@classmethod``, as in
    SimpleERP. The console script calls a ``@staticmethod``, because nothing sits at module level.
    """

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for node in ast.walk(self.parse(path)):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if any(self.name_of(decorator) == "classmethod" for decorator in node.decorator_list):
                    found.append(f"{self.where(path, node.lineno)} {node.name} is a classmethod")
        return sorted(found)
