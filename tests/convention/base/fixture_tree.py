from __future__ import annotations

import shutil
from pathlib import Path
from typing import ClassVar


class FixtureTree:
    """Copies a folder of fixtures, written ``*.py.txt`` so that nothing reads them as code, into a tree of ``.py``."""

    FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[1] / "fixtures"

    def materialise(self, name: str, target: Path) -> Path:
        source = self.FOLDER / name
        for path in sorted(source.rglob("*.txt")):
            copy = target / path.relative_to(source).with_suffix("")
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, copy)
        return target
