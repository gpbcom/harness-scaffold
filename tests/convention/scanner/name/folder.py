from __future__ import annotations

from pathlib import Path
from typing import ClassVar, FrozenSet, List, Set, Tuple

from tests.convention.base.rule import RuleScanner
from tests.convention.helpers import SOURCE_FOLDER, TESTS_FOLDER


class FolderNameScanner(RuleScanner):
    """Every folder below ``src/hscaffold/`` and ``tests/`` is named by one singular word.

    A name holds no ``_`` and no ``-``: a name of several words becomes nested folders, so ``git_hosts`` is
    ``git/host``. A name is singular when it is its own singular, as judged by the rule of ``entity-folders``, or when
    it is listed in ``UNCOUNTABLE``. A folder is judged when a Python file sits in it or below it, and the
    ``templates`` data folders, the bootstrap harness's tests (D34), the broken fixtures and the caches are left out.
    """

    UNCOUNTABLE: ClassVar[FrozenSet[str]] = frozenset(
        {"access", "analysis", "news", "process", "progress", "settings", "status"}
    )
    LEFT_OUT: ClassVar[Tuple[str, ...]] = ("tests/harness/", "tests/ci/", "tests/convention/fixtures/")
    CACHES: ClassVar[FrozenSet[str]] = frozenset({"__pycache__", ".graphify"})
    DATA_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({"templates"})

    def _singular(self, name: str) -> str:
        if name.endswith("ies"):
            return f"{name[:-3]}y"
        if name.endswith(("sses", "statuses", "ches", "xes")):
            return name[:-2]
        if name.endswith("s") and not name.endswith("ss"):
            return name[:-1]
        return name

    def _problem(self, name: str) -> str:
        if "_" in name or "-" in name:
            return "holds several words"
        if name not in self.UNCOUNTABLE and self._singular(name) != name:
            return "is not singular"
        return ""

    def _folders(self) -> Set[Path]:
        folders: Set[Path] = set()
        for path in self.all_files():
            if self.relative(path).startswith(self.LEFT_OUT) or self.DATA_FOLDERS & set(path.parts):
                continue
            for parent in path.parents:
                if parent in (self.root / SOURCE_FOLDER, self.root / TESTS_FOLDER, self.root):
                    break
                folders.add(parent)
        return folders

    def breaches(self) -> List[str]:
        found: List[str] = []
        for folder in self._folders():
            problem = self._problem(folder.name) if folder.name not in self.CACHES else ""
            if problem:
                found.append(f"{self.relative(folder)} {problem}: use one singular word, nested folders for several")
        return sorted(found)
