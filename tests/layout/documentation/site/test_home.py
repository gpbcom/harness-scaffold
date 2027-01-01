from __future__ import annotations

# Standard library imports
from pathlib import Path
from re import sub
from typing import ClassVar, List

# Third-party imports
import pytest


class TestHomePage:
    HOME: ClassVar[Path] = Path(__file__).resolve().parents[4] / "docs" / "index.md"

    def _text(self) -> str:
        with open(self.HOME, encoding="utf-8") as handle:
            return handle.read()

    def _list_items(self) -> List[str]:
        items: List[str] = []
        inside = False
        for line in self._text().splitlines():
            if line.startswith("- "):
                items.append(line)
                inside = True
            elif inside and line.startswith("  "):
                items[-1] = f"{items[-1]} {line.strip()}"
            else:
                inside = False
        return items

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
            "demo/index.md",
        ],
    )
    def test_the_home_page_links_its_entry_points(self, target: str) -> None:
        assert f"]({target})" in self._text()

    def test_the_home_page_says_its_demo_link_leads_to_a_screencast(self) -> None:
        items = [item for item in self._list_items() if "](demo/index.md)" in item]
        assert len(items) == 1
        words = sub(r"\]\([^)]*\)", "]", items[0]).lower()
        assert "demo" in words or "screencast" in words

    def test_the_home_page_holds_one_mermaid_diagram(self) -> None:
        fences = [line for line in self._text().splitlines() if line.startswith("```mermaid")]
        assert len(fences) == 1

    def test_the_home_page_no_longer_announces_the_documentation(self) -> None:
        assert "will hold" not in self._text()
