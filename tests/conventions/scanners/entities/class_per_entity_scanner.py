from __future__ import annotations

import re
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

from tests.conventions.base.rule_scanner import RuleScanner


class ClassPerEntityScanner(RuleScanner):
    """One class and one file per entity: no two classes of a folder whose names differ only in their last word.

    ``HarnessConfigLoader`` beside ``HarnessConfigWriter``, or ``ThemeIcons`` beside ``ThemePalette``, split one entity
    by operation: every operation on it goes in one class, such as ``HarnessConfigFile`` or ``Theme``. A name of one
    word has no stem. Exceptions (``SE``), the enums of an ``enums.py``, the bootstrap harness's tests (D34) and the
    ``Test`` classes are left out: a test class follows the source file it mirrors, and several of them for one file
    share a folder of its name (AGENT.md, "Tests").
    """

    WORD: ClassVar[re.Pattern[str]] = re.compile(r"[A-Z][a-z0-9]*")
    LEFT_OUT_PREFIXES: ClassVar[Tuple[str, ...]] = ("SE", "Test")
    HARNESS_TESTS: ClassVar[Tuple[str, ...]] = ("tests/harness/", "tests/ci/")

    def _stem(self, name: str) -> str:
        words = self.WORD.findall(name)
        return "".join(words[:-1]) if len(words) > 1 else ""

    def breaches(self) -> List[str]:
        stems: Dict[Tuple[Path, str], List[str]] = {}
        for path in self.all_files():
            if path.name == "enums.py" or self.relative(path).startswith(self.HARNESS_TESTS):
                continue
            for node in self.top_classes(path):
                stem = self._stem(node.name)
                if stem and not node.name.startswith(self.LEFT_OUT_PREFIXES):
                    stems.setdefault((path.parent, stem), []).append(node.name)
        found: List[str] = []
        for (folder, stem), names in stems.items():
            if len(names) > 1:
                where = folder.relative_to(self.root).as_posix()
                found.append(f"{where} splits the entity {stem} into {', '.join(sorted(names))}: make it one class")
        return sorted(found)
