from __future__ import annotations

# Standard library imports
from pathlib import Path
from textwrap import dedent
from typing import ClassVar

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.technical.page.page import TechnicalPage


class TestTechnicalPage:
    SAMPLE: ClassVar[str] = dedent("""\
    # The title

    Intro with `src/a.py` and [a link](other.md#top).

    ## First

    ```python
    ## not a heading
    print("x")
    ```

    | Name | Value |
    | --- | --- |
    | `a` | 1 |
    | b | `two` |

    ## Second

    ```yaml
    key: value
    ```

    ```text
    tree
    ```

    Text with [site](https://example.com/x) and `name`.
    """)

    def _page(self, tmp_path: Path, text: str = "") -> TechnicalPage:
        path = tmp_path / "page.md"
        path.write_text(text or self.SAMPLE, encoding="utf-8")
        return TechnicalPage(path)

    def test_the_title_is_the_first_line_without_its_marker(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).title() == "The title"

    def test_a_first_line_that_is_no_title_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(AssertionError, match=r"page\.md"):
            self._page(tmp_path, "Plain\n").title()

    def test_headings_skip_fenced_blocks(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).headings() == ["First", "Second"]

    def test_a_section_runs_to_the_next_heading(self, tmp_path: Path) -> None:
        section = self._page(tmp_path).section("First")
        assert "## not a heading" in section
        assert "key: value" not in section

    def test_the_last_section_runs_to_the_end(self, tmp_path: Path) -> None:
        assert "Text with" in self._page(tmp_path).section("Second")

    def test_a_missing_section_names_the_page_and_the_heading(self, tmp_path: Path) -> None:
        with pytest.raises(AssertionError, match=r"page\.md.*Nope"):
            self._page(tmp_path).section("Nope")

    def test_blocks_are_picked_by_language(self, tmp_path: Path) -> None:
        page = self._page(tmp_path)
        assert page.blocks("yaml") == ["key: value"]
        assert page.blocks("text") == ["tree"]
        assert page.blocks("mermaid") == []

    def test_blocks_can_be_limited_to_a_section(self, tmp_path: Path) -> None:
        page = self._page(tmp_path)
        assert page.blocks("python", "First") == ['## not a heading\nprint("x")']
        assert page.blocks("python", "Second") == []

    def test_the_table_is_keyed_by_its_header_without_backticks(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).table("First") == [
            {"Name": "a", "Value": "1"},
            {"Name": "b", "Value": "two"},
        ]

    def test_a_section_without_a_table_has_no_rows(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).table("Second") == []

    def test_links_are_listed_in_order(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).links() == ["other.md#top", "https://example.com/x"]

    def test_code_names_skip_fenced_blocks(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).code_names() == ["src/a.py", "a", "two", "name"]

    def test_a_broken_relative_link_is_reported(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).missing_targets() == ["other.md#top"]

    def test_an_existing_relative_link_is_not_reported(self, tmp_path: Path) -> None:
        (tmp_path / "other.md").write_text("# Other\n", encoding="utf-8")
        assert self._page(tmp_path).missing_targets() == []

    @pytest.mark.parametrize("kind", ["blob", "tree"])
    def test_a_broken_repository_url_is_reported(self, tmp_path: Path, kind: str) -> None:
        url = f"{TechnicalPage.REPOSITORY_URL}{kind}/develop/no/such/path.py"
        assert self._page(tmp_path, f"# T\n\n[x]({url})\n").missing_targets() == [url]

    def test_an_existing_repository_url_is_not_reported(self, tmp_path: Path) -> None:
        url = f"{TechnicalPage.REPOSITORY_URL}blob/develop/AGENT.md"
        assert self._page(tmp_path, f"# T\n\n[x]({url})\n").missing_targets() == []

    @pytest.mark.parametrize("target", ["https://example.com/a", "mailto:a@b.c", "#anchor"])
    def test_external_and_anchor_targets_are_ignored(self, tmp_path: Path, target: str) -> None:
        assert self._page(tmp_path, f"# T\n\n[x]({target})\n").missing_targets() == []
