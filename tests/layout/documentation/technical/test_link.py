from __future__ import annotations

# Standard library imports
import importlib
from pathlib import Path
from typing import ClassVar, List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.technical.page.page import TechnicalPage


class TestTechnicalLinks:
    FOLDER: ClassVar[Path] = TechnicalPage.ROOT / "docs" / "technical"
    PAGES: ClassVar[List[Path]] = sorted(FOLDER.rglob("*.md"))
    IDS: ClassVar[List[str]] = [str(p).split("docs/technical/", 1)[1] for p in PAGES]
    PATH_PREFIXES: ClassVar[Tuple[str, ...]] = ("src/", "tests/", "docs/")
    SKIPPED: ClassVar[Tuple[str, ...]] = (" ", "<", "*", "...")

    def _checked(self, page: TechnicalPage) -> List[str]:
        return [n for n in page.code_names() if not any(mark in n for mark in self.SKIPPED)]

    def _importable(self, name: str) -> bool:
        try:
            importlib.import_module(name)
            return True
        except ImportError:
            module, _, attribute = name.rpartition(".")
            try:
                return hasattr(importlib.import_module(module), attribute)
            except ImportError:
                return False

    @pytest.mark.parametrize("path", PAGES, ids=IDS)
    def test_every_link_of_a_page_has_a_target(self, path: Path) -> None:
        assert TechnicalPage(path).missing_targets() == []

    @pytest.mark.parametrize("path", PAGES, ids=IDS)
    def test_every_repository_path_of_a_page_exists(self, path: Path) -> None:
        names = self._checked(TechnicalPage(path))
        paths = [n for n in names if n.startswith(self.PATH_PREFIXES)]
        assert [n for n in paths if not (TechnicalPage.ROOT / n).exists()] == []

    @pytest.mark.parametrize("path", PAGES, ids=IDS)
    def test_every_hscaffold_name_of_a_page_imports(self, path: Path) -> None:
        names = self._checked(TechnicalPage(path))
        dotted = [n for n in names if n.startswith("hscaffold.") and n.count(".") >= 2]
        assert [n for n in dotted if not self._importable(n)] == []
