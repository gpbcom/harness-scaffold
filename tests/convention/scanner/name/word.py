from __future__ import annotations

from pathlib import PurePosixPath
from typing import ClassVar, FrozenSet, List, Tuple


class FolderWord:
    """The judgement of the ``folder-names`` rule: every folder below its bases is named by one singular word.

    A name holds no ``_`` and no ``-``: a name of several words becomes nested folders, so ``git_hosts`` is
    ``git/host``. A name is singular when it is its own singular, or when it is listed in ``UNCOUNTABLE``. A folder is
    judged when a Python file sits in it or below it, and the ``templates`` data folders, the bootstrap harness's tests
    (D34), the broken fixtures and the caches are left out.

    It is the one definition of the rule: ``FolderNameScanner`` judges the folders of a tree with it, and the bootstrap
    harness's plan check (``check_plan.py``) the folders of the files a plan's task would write, before the plan is
    approved. The harness loads this file by its path, so it imports nothing of the repository, and its bases are
    given by the caller, from ``tests/convention/helpers.py``.
    """

    UNCOUNTABLE: ClassVar[FrozenSet[str]] = frozenset(
        {"access", "analysis", "news", "process", "progress", "settings", "status"}
    )
    LEFT_OUT: ClassVar[Tuple[str, ...]] = ("tests/harness/", "tests/ci/", "tests/convention/fixtures/")
    CACHES: ClassVar[FrozenSet[str]] = frozenset({"__pycache__", ".graphify"})
    DATA_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({"templates"})
    PYTHON_SUFFIX: ClassVar[str] = ".py"

    def __init__(self, bases: Tuple[str, ...]) -> None:
        self.bases = bases

    def _singular(self, name: str) -> str:
        if name.endswith("ies"):
            return f"{name[:-3]}y"
        if name.endswith(("sses", "statuses", "ches", "xes")):
            return name[:-2]
        if name.endswith("s") and not name.endswith("ss"):
            return name[:-1]
        return name

    def folders(self, relative: str) -> List[str]:
        """Return the folders the rule judges for one file, as posix paths from the root, the deepest first."""
        path = PurePosixPath(relative)
        if path.suffix != self.PYTHON_SUFFIX or relative.startswith(self.LEFT_OUT):
            return []
        if self.DATA_FOLDERS & set(path.parts) or not relative.startswith(tuple(f"{base}/" for base in self.bases)):
            return []
        found: List[str] = []
        for parent in path.parents:
            if parent.as_posix() in (*self.bases, "."):
                break
            found.append(parent.as_posix())
        return found

    def problem(self, folder: str) -> str:
        """Return why a folder's name breaks the rule, ``holds several words`` or ``is not singular``, or nothing."""
        name = PurePosixPath(folder).name
        if name in self.CACHES:
            return ""
        if "_" in name or "-" in name:
            return "holds several words"
        if name not in self.UNCOUNTABLE and self._singular(name) != name:
            return "is not singular"
        return ""
