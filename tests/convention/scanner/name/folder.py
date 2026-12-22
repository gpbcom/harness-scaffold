from __future__ import annotations

from pathlib import Path
from typing import List, Set

from tests.convention.base.rule import RuleScanner
from tests.convention.helpers import SOURCE_FOLDER, TESTS_FOLDER
from tests.convention.scanner.name.word import FolderWord


class FolderNameScanner(RuleScanner):
    """Every folder below ``src/hscaffold/`` and ``tests/`` is named by one singular word.

    A name holds no ``_`` and no ``-``: a name of several words becomes nested folders, so ``git_hosts`` is
    ``git/host``. A name is singular when it is its own singular, as judged by the rule of ``entity-folders``, or when
    it is listed in ``UNCOUNTABLE``. A folder is judged when a Python file sits in it or below it, and the
    ``templates`` data folders, the bootstrap harness's tests (D34), the broken fixtures and the caches are left out.
    The judgement is ``FolderWord``'s, which the bootstrap harness's plan check applies too.
    """

    def __init__(self, root: Path) -> None:
        super().__init__(root)
        self.word = FolderWord((SOURCE_FOLDER, TESTS_FOLDER))

    def breaches(self) -> List[str]:
        found: Set[str] = set()
        for path in self.all_files():
            for folder in self.word.folders(self.relative(path)):
                problem = self.word.problem(folder)
                if problem:
                    found.add(f"{folder} {problem}: use one singular word, nested folders for several")
        return sorted(found)
