from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Set, Tuple

from tests.conventions.base.rule_scanner import RuleScanner
from tests.conventions.helpers import SOURCE_FOLDER, TESTS_FOLDER, UNRELATED_SIBLINGS


class SiblingFolderScanner(RuleScanner):
    """One parent folder per entity or operation: no two sibling folders whose names share their first word.

    ``drift/`` beside ``drift_reports/``, or ``manifests/`` beside ``manifest_entries/``, spread the files of one
    entity or one operation over several folders: they go in one parent folder, such as ``drift/`` with ``findings/``
    and ``reports/``, or ``manifests/`` with ``entries/``. A folder's first word is the part of its singular name
    before the first ``_``. A folder whose name only happens to start like a sibling's is listed, with the reason, in
    ``UNRELATED_SIBLINGS`` of ``helpers.py``, as its path below ``src/hscaffold/`` or ``tests/``. ``exceptions/``
    folders and the bootstrap harness's tests (D34) are left out.
    """

    LEFT_OUT: ClassVar[FrozenSet[str]] = frozenset({"exceptions"})
    HARNESS_TESTS: ClassVar[Tuple[str, ...]] = ("tests/harness/", "tests/ci/")

    def _singular(self, name: str) -> str:
        if name.endswith("ies"):
            return f"{name[:-3]}y"
        if name.endswith(("sses", "statuses")):
            return name[:-2]
        if name.endswith("s") and not name.endswith("ss"):
            return name[:-1]
        return name

    def _first_word(self, name: str) -> str:
        return self._singular(name.split("_")[0]) if "_" in name else self._singular(name)

    def _below_root(self, folder: Path) -> str:
        relative = self.relative(folder)
        for root in (SOURCE_FOLDER, TESTS_FOLDER):
            if relative.startswith(f"{root}/"):
                return relative.removeprefix(f"{root}/")
        return relative

    def _folders(self) -> Set[Path]:
        folders: Set[Path] = set()
        for path in self.all_files():
            if self.relative(path).startswith(self.HARNESS_TESTS):
                continue
            for parent in path.parents:
                if parent in (self.root / SOURCE_FOLDER, self.root / TESTS_FOLDER, self.root):
                    break
                folders.add(parent)
        return folders

    def breaches(self) -> List[str]:
        groups: Dict[Tuple[Path, str], List[str]] = {}
        for folder in self._folders():
            if folder.name in self.LEFT_OUT or self._below_root(folder) in UNRELATED_SIBLINGS:
                continue
            groups.setdefault((folder.parent, self._first_word(folder.name)), []).append(folder.name)
        found: List[str] = []
        for (parent, word), names in groups.items():
            if len(names) > 1:
                where = self.relative(parent)
                found.append(f"{where}: {', '.join(sorted(names))} share {word}: put them in one parent folder")
        return sorted(found)
