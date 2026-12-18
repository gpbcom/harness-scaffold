from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List, Tuple

from tests.convention.base.rule import RuleScanner
from tests.convention.helpers import SKIPPED_FOLDERS


class DataPlacementScanner(RuleScanner):
    """The engine's data stays in ``src/hscaffold/conf/``: YAML only there, Markdown only in ``conf/templates/``.

    A ``README.md`` may sit anywhere.
    """

    PACKAGE: ClassVar[Tuple[str, ...]] = ("src", "hscaffold")
    CONF: ClassVar[Tuple[str, ...]] = ("src", "hscaffold", "conf")
    TEMPLATES: ClassVar[Tuple[str, ...]] = ("src", "hscaffold", "conf", "templates")
    README: ClassVar[str] = "README.md"

    def _below(self, path: Path, folder: Tuple[str, ...]) -> bool:
        parts = path.relative_to(self.root).parts
        return parts[: len(folder)] == folder

    def breaches(self) -> List[str]:
        found: List[str] = []
        base = self.root.joinpath(*self.PACKAGE)
        if not base.is_dir():
            return found
        for path in base.rglob("*"):
            if not path.is_file() or SKIPPED_FOLDERS & set(path.relative_to(self.root).parts):
                continue
            if path.suffix in (".yaml", ".yml") and not self._below(path, self.CONF):
                found.append(f"{self.relative(path)} is YAML, so it belongs in src/hscaffold/conf/")
            elif path.suffix == ".md" and path.name != self.README and not self._below(path, self.TEMPLATES):
                found.append(f"{self.relative(path)} is Markdown, so it belongs in src/hscaffold/conf/templates/")
        return sorted(found)
