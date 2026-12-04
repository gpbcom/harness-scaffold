from __future__ import annotations

import tomllib
from pathlib import Path
from typing import List


class TestPytestSettings:
    ROOT = Path(__file__).resolve().parents[2]

    def _addopts(self) -> List[str]:
        settings = tomllib.loads((self.ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        return str(settings["tool"]["pytest"]["ini_options"]["addopts"]).split()

    def test_test_files_are_imported_by_path(self) -> None:
        assert "--import-mode=importlib" in self._addopts()
