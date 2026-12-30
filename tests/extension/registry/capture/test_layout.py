from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import List


class TestLayout:
    SOURCE = Path(__file__).resolve().parents[4] / "src" / "hscaffold"
    DRIVER = SOURCE / "extension" / "adapter" / "capture" / "playwright"
    DRIVER_NAMES = re.compile(r"\b(?:Application)?BrowserCapture\b")

    def files(self) -> List[Path]:
        return sorted(self.SOURCE.rglob("*.py"))

    def others(self) -> List[Path]:
        return [path for path in self.files() if not path.is_relative_to(self.DRIVER)]

    def imports_playwright(self, path: Path) -> bool:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            modules: List[str] = []
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                modules = [node.module]
            if any(module.split(".")[0] == "playwright" for module in modules):
                return True
        return False

    def test_the_driver_folder_is_where_playwright_is_imported(self) -> None:
        inside = [path for path in self.files() if path.is_relative_to(self.DRIVER)]

        assert [path for path in inside if self.imports_playwright(path)]

    def test_no_file_outside_the_driver_folder_imports_playwright(self) -> None:
        offenders = [str(path.relative_to(self.SOURCE)) for path in self.others() if self.imports_playwright(path)]

        assert offenders == []

    def test_no_file_outside_the_driver_folder_names_a_playwright_driver_class(self) -> None:
        offenders = [
            str(path.relative_to(self.SOURCE))
            for path in self.others()
            if self.DRIVER_NAMES.search(path.read_text(encoding="utf-8"))
        ]

        assert offenders == []
