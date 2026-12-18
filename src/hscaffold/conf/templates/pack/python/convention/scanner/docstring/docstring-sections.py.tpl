from __future__ import annotations

import ast
import inspect
from typing import ClassVar, List, Optional, Tuple

from tests.convention.base.scanner import RuleScanner


class DocstringSectionScanner(RuleScanner):
    """A docstring is a summary line, then only Google sections: Attributes, Args, Returns, Yields, Raises, Notes."""

    RULE: ClassVar[str] = "docstring-sections"
    TITLE: ClassVar[str] = "docstring sections"

    SECTIONS: ClassVar[Tuple[str, ...]] = ("Attributes:", "Args:", "Returns:", "Yields:", "Raises:", "Notes:")
    FORM_FEED: ClassVar[str] = "\f"

    def _offender(self, docstring: str) -> Optional[Tuple[int, str]]:
        lines = inspect.cleandoc(docstring).split("\n")
        start = 1
        for index, line in enumerate(lines):
            if line.strip(" \t") == self.FORM_FEED:
                start = index + 1
                break
        for index in range(start, len(lines)):
            line = lines[index]
            if line.strip() and not line[0].isspace() and line.strip() not in self.SECTIONS:
                return index, line.strip()
        return None

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            for node in ast.walk(self.parse(path)):
                if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                text = ast.get_docstring(node, clean=False)
                offender = self._offender(text) if text else None
                if offender is not None:
                    found.append(f"{self.where(path, node.lineno + offender[0])} {node.name}: {offender[1][:60]}")
        return sorted(found)
