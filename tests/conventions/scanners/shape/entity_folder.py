from __future__ import annotations

from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional, Set, Tuple

from tests.conventions.base.rule import RuleScanner
from tests.conventions.helpers import SOURCE_FOLDER


class EntityFolderScanner(RuleScanner):
    """A file's name never starts with the name of a folder it sits in.

    The folders are all those between ``src/hscaffold/`` (or ``tests/``) and the file, and each counts under its own
    name and its singular, so ``doctors/diagnostic.py`` must be ``doctors/diagnostic.py``. A leading ``test_`` is
    not part of the name. A file named exactly like its folder's entity (``folders/folder.py``) has no prefix. The
    grouped exception files, ``<model>_exceptions.py`` and ``<domain>_errors.py``, which ``exception-shape`` judges, are
    left alone, and so are the bootstrap harness's own tests.
    """

    EXEMPT_FILES: ClassVar[FrozenSet[str]] = frozenset({"__init__.py", "conftest.py", "helpers.py", "enums.py"})
    EXEMPT_SUFFIXES: ClassVar[Tuple[str, ...]] = ("_exceptions", "_errors")
    EXEMPT_FOLDERS: ClassVar[Tuple[str, ...]] = ("tests/harness/", "tests/ci/", "tests/conventions/fixtures/")

    def _singular(self, name: str) -> str:
        if name.endswith("ies"):
            return f"{name[:-3]}y"
        if name.endswith(("sses", "statuses", "ches", "xes")):
            return name[:-2]
        if name.endswith("s") and not name.endswith("ss"):
            return name[:-1]
        return name

    def _prefixes(self, folders: List[str]) -> Set[str]:
        found: Set[str] = set()
        for folder in folders:
            found.update({folder, self._singular(folder)})
        return found

    def _breach(self, path: Path) -> Optional[str]:
        relative = self.relative(path)
        if path.name in self.EXEMPT_FILES or path.stem.endswith(self.EXEMPT_SUFFIXES):
            return None
        if relative.startswith(self.EXEMPT_FOLDERS):
            return None
        base = self.root / (SOURCE_FOLDER if relative.startswith(f"{SOURCE_FOLDER}/") else "tests")
        stem = path.stem.removeprefix("test_")
        for prefix in sorted(self._prefixes(list(path.relative_to(base).parts[:-1])), key=len, reverse=True):
            if stem.startswith(f"{prefix}_") and len(stem) > len(prefix) + 1:
                return f"{relative}: starts with the folder name {prefix}_"
        return None

    def breaches(self) -> List[str]:
        found = [self._breach(path) for path in self.all_files()]
        return sorted({report for report in found if report})
