from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional

from tests.convention.base.rule import RuleScanner
from tests.convention.scanner.exception.name import ExceptionNameScanner


class ExceptionShapeScanner(RuleScanner):
    """Exceptions share ``exception/<model>_exceptions.py`` or ``exception/<domain>_errors.py``.

    The first class of a model file is ``SEInvalid<Model>Exception``, and of a family file ``SE<Domain>Error``, the
    other classes deriving from it. The three roots of the hierarchy are exempt in one file, and only there.
    """

    ROOTS_FILE: ClassVar[str] = "src/hscaffold/core/exception/base_exceptions.py"
    ROOTS: ClassVar[FrozenSet[str]] = frozenset({"SEException", "SEError", "SEInvalidModelException"})
    WORD_BOUNDARY: ClassVar[re.Pattern[str]] = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")

    def _stem(self, name: str, prefix: str, end: str) -> Optional[str]:
        if not (name.startswith(prefix) and name.endswith(end)) or len(name) <= len(prefix) + len(end):
            return None
        return name[len(prefix) : len(name) - len(end)]

    def _breaks(self, path: Path, node: ast.ClassDef, first: ast.ClassDef) -> bool:
        if "exception" not in path.relative_to(self.root).parts[:-1]:
            return True
        if path.name.endswith("_exceptions.py"):
            file_stem, prefix, end = path.name[: -len("_exceptions.py")], "SEInvalid", "Exception"
        elif path.name.endswith("_errors.py"):
            file_stem, prefix, end = path.name[: -len("_errors.py")], "SE", "Error"
        else:
            return True
        stem = self._stem(first.name, prefix, end)
        if stem is None or self.WORD_BOUNDARY.sub("_", stem).lower() != file_stem:
            return True
        derived = self.derived([(path, item) for item in self.top_classes(path)], frozenset({first.name}))
        return node.name != first.name and (path, node.name) not in derived

    def breaches(self) -> List[str]:
        classes = self.source_classes()
        exceptions = self.derived(classes, ExceptionNameScanner.ROOT_EXCEPTIONS)
        found: List[str] = []
        for path, node in classes:
            is_root = self.relative(path) == self.ROOTS_FILE and node.name in self.ROOTS
            if (path, node.name) not in exceptions or is_root:
                continue
            if self._breaks(path, node, self.top_classes(path)[0]):
                found.append(f"{self.where(path, node.lineno)} {node.name} breaks the shape of its file")
        return sorted(found)
