from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.mockup.skeleton.skeleton import MockupSkeleton


class TestMockupSkeleton:
    ENTITY_PAGE = """\
# E-F6-01 Contact

## Purpose

A contact.

## Fields

| Field | Type | Required |
| --- | --- | --- |
| `name` | Text | Yes |
| `email` | Email | Yes |
| `status` | Status | No |

## Relations

| Other | Kind |
| --- | --- |
| `ignored` | Link |
"""

    def _mockup(self) -> Mockup:
        return Mockup(
            path="docs/mockups/f06/states/s-f6-01-empty-desktop.html",
            screen="S-F6-01",
            state="empty",
            interface="web",
            device="desktop",
            persona="U05",
            sources="sha256:" + "a" * 64,
            generated_by="hscaffold 0.1.0",
        )

    def _state(self) -> ScreenState:
        return ScreenState(
            screen="S-F6-01",
            owner="f06",
            state="empty",
            personas=["U05"],
            entities=["E-F6-01"],
            links=[],
            devices=["desktop"],
            images="generated",
            page="docs/specs/f06/s-f6-01-pipeline.md",
            line=12,
        )

    def _page(self, tmp_path: Path, text: str) -> Path:
        path = tmp_path / "e-f6-01-contact.md"
        path.write_text(text, encoding="utf-8")
        return path

    def _render(self, fields: List[str], tokens: Optional[str] = None) -> str:
        return MockupSkeleton().render(self._mockup(), self._state(), fields, tokens)

    def test_the_fields_are_the_first_column_of_the_fields_table(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, self.ENTITY_PAGE)
        assert MockupSkeleton().fields(page) == ["name", "email", "status"]

    def test_a_page_without_a_fields_section_has_no_field(self, tmp_path: Path) -> None:
        assert MockupSkeleton().fields(self._page(tmp_path, "# E-F6-01 Contact\n\n## Purpose\n\nA contact.\n")) == []

    def test_the_page_is_html_5_with_the_screen_the_state_and_the_device(self) -> None:
        html = self._render(["name"])
        assert html.lstrip().lower().startswith("<!doctype html>")
        for expected in ("S-F6-01", "empty", "desktop"):
            assert expected in html

    def test_the_table_has_a_column_per_field(self) -> None:
        html = self._render(["name", "email", "status"])
        assert len(re.findall(r"<th[ >]", html)) == 3
        for field in ("name", "email", "status"):
            assert f"<th>{field}</th>" in html or field in html

    def test_each_cell_is_a_marked_placeholder(self) -> None:
        html = self._render(["name", "email", "status"])
        assert html.count('<td data-placeholder="true">') == 3
        assert '<td data-placeholder="true">[email]</td>' in html

    def test_a_value_is_escaped(self) -> None:
        html = self._render(["<b>name</b>"])
        assert "<b>name</b>" not in html
        assert "&lt;b&gt;name&lt;/b&gt;" in html

    def test_the_tokens_file_is_named_or_none(self) -> None:
        assert "docs/tokens.css" in self._render(["name"], tokens="docs/tokens.css")
        assert "none" in self._render(["name"])

    def test_the_page_holds_no_script(self) -> None:
        assert "<script" not in self._render(["name"]).lower()

    def test_the_page_holds_no_external_url(self) -> None:
        assert re.search(r"https?://", self._render(["name"], tokens="docs/tokens.css")) is None
