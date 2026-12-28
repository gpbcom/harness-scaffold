from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar

# Third-party imports
import pytest


class TestHomePage:
    HOME: ClassVar[Path] = Path(__file__).resolve().parents[4] / "docs" / "index.md"

    def _text(self) -> str:
        with open(self.HOME, encoding="utf-8") as handle:
            return handle.read()

    def test_the_home_page_starts_with_a_title(self) -> None:
        assert self._text().startswith("# ")

    @pytest.mark.parametrize(
        "target",
        [
            "manual/index.md",
            "manual/install.md",
            "technical/index.md",
            "technical/guides/pack.md",
            "technical/guides/adapter.md",
        ],
    )
    def test_the_home_page_links_its_entry_points(self, target: str) -> None:
        assert f"]({target})" in self._text()

    def test_the_home_page_holds_one_mermaid_diagram(self) -> None:
        fences = [line for line in self._text().splitlines() if line.startswith("```mermaid")]
        assert len(fences) == 1

    def test_the_home_page_no_longer_announces_the_documentation(self) -> None:
        assert "will hold" not in self._text()
