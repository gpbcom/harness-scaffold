from __future__ import annotations

import ast
from pathlib import Path
from typing import ClassVar, FrozenSet, List

from tests.convention.base.scanner import RuleScanner


class OneClassPerFileScanner(RuleScanner):
    """Never more than one class in one file, but in a folder's ``enums.py`` and a model's grouped exceptions file."""

    RULE: ClassVar[str] = "one-class-per-file"
    TITLE: ClassVar[str] = "one class per file"

    ENUM_BASES: ClassVar[FrozenSet[str]] = frozenset({"Enum", "StrEnum", "IntEnum", "Flag", "IntFlag"})

    def _grouped(self, path: Path, classes: List[ast.ClassDef]) -> bool:
        if path.name == "enums.py":
            known = self.ENUM_BASES | {node.name for node in classes}
            return all(self.base_names(node) & known for node in classes)
        in_folder = bool({"exception", "exceptions"} & set(path.relative_to(self.root).parts[:-1]))
        named = path.name.endswith(("_exceptions.py", "_errors.py"))
        return in_folder and named and all(node.name.startswith("SE") for node in classes)

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.all_files():
            classes = self.top_classes(path)
            if len(classes) > 1 and not self._grouped(path, classes):
                found.append(f"{self.relative(path)} holds {len(classes)} classes")
        return sorted(found)
