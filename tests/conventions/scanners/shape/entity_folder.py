from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional

from tests.conventions.base.rule import RuleScanner
from tests.conventions.helpers import NO_ENTITY_FOLDERS, SOURCE_FOLDER


class EntityFolderScanner(RuleScanner):
    """One folder per entity: below a feature folder, a folder holds only the files of the entity it is named after.

    The feature folder is the first folder below ``src/hscaffold/``, or the second below ``modules/`` and ``packs/``,
    or the third below ``adapters/``. Files directly in a feature folder are about no entity. A folder's entity is its
    name made singular, and a file belongs to it when its name, without ``test_``, starts with it. A domain's
    ``exceptions/`` folder holds the grouped files of its models and families, which ``exception-shape`` judges.
    """

    EXEMPT_FILES: ClassVar[FrozenSet[str]] = frozenset({"__init__.py", "conftest.py", "helpers.py", "enums.py"})
    DEEP_CONTAINERS: ClassVar[Dict[str, int]] = {"models": 2, "modules": 2, "packs": 2, "adapters": 3}

    def _singular(self, name: str) -> str:
        if name.endswith("ies"):
            return f"{name[:-3]}y"
        if name.endswith(("sses", "statuses", "ches", "xes")):
            return name[:-2]
        if name.endswith("s") and not name.endswith("ss"):
            return name[:-1]
        return name

    def _breach(self, path: Path) -> Optional[str]:
        if path.name in self.EXEMPT_FILES or self.relative(path.parent) in NO_ENTITY_FOLDERS:
            return None
        if path.parent.name == "exceptions":
            return None
        parts = path.relative_to(self.root / SOURCE_FOLDER).parts
        rest = parts[self.DEEP_CONTAINERS.get(parts[0], 1) :]
        if len(rest) < 2:
            return None
        entity = self._singular(rest[0])
        if path.name.removeprefix("test_").startswith(entity):
            return None
        return f"{self.relative(path)}: not of {entity}"

    def breaches(self) -> List[str]:
        found = [self._breach(path) for path in self.source_files()]
        return sorted({report for report in found if report})
