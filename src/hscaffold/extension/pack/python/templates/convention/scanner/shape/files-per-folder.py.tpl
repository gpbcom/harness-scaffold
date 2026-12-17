from __future__ import annotations

from typing import ClassVar, Dict, FrozenSet, List

from tests.convention.base.scanner import RuleScanner


class FilesPerFolderScanner(RuleScanner):
    """Never more than five Python files in one folder, ``__init__.py`` and ``conftest.py`` left out."""

    RULE: ClassVar[str] = "files-per-folder"
    TITLE: ClassVar[str] = "files per folder"

    FOLDER_LIMIT: ClassVar[int] = 5
    FOLDER_LIMIT_IGNORES: ClassVar[FrozenSet[str]] = frozenset({"__init__.py", "conftest.py"})

    def breaches(self) -> List[str]:
        folders: Dict[str, List[str]] = {}
        for path in self.all_files():
            if path.name not in self.FOLDER_LIMIT_IGNORES:
                folders.setdefault(self.relative(path.parent), []).append(self.relative(path))
        return sorted(
            f"{names[0]} is one of {len(names)} files of {folder}"
            for folder, names in folders.items()
            if len(names) > self.FOLDER_LIMIT
        )
