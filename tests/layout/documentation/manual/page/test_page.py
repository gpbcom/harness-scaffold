from __future__ import annotations

# Standard library imports
from pathlib import Path
from textwrap import dedent
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.manual.page.page import ManualPage


class TestManualPage:
    SAMPLE: ClassVar[str] = dedent("""\
    # The title

    Intro with [a link](other.md#top).

    ## First

    ```console
    ## not a heading
    $ hscaffold --version
    ```

    ## Second

    ```shell
    pip install x
    ```

    Text with [site](https://example.com/x).
    """)

    def _page(self, tmp_path: Path, text: str = "") -> ManualPage:
        path = tmp_path / "page.md"
        path.write_text(text or self.SAMPLE, encoding="utf-8")
        return ManualPage(path)

    def test_the_page_keeps_its_file_name_and_text(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "# T\n\nBody\n")
        assert page.name == "page.md"
        assert page.text().splitlines() == ["# T", "", "Body"]

    def test_the_title_is_the_first_line_without_its_marker(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).title() == "The title"

    def test_a_first_line_that_is_no_title_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(AssertionError, match=r"page\.md"):
            self._page(tmp_path, "Plain\n").title()

    def test_prose_leaves_the_fenced_blocks_out(self, tmp_path: Path) -> None:
        prose = self._page(tmp_path).prose()
        assert "Text with [site](https://example.com/x)." in prose
        assert "pip install x" not in prose
        assert not any(line.startswith("```") for line in prose)

    def test_headings_skip_fenced_blocks(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).headings() == ["First", "Second"]

    def test_a_section_runs_to_the_next_heading(self, tmp_path: Path) -> None:
        section = self._page(tmp_path).section("First")
        assert "## not a heading" in section
        assert "pip install x" not in section

    def test_a_missing_section_names_the_page_and_the_heading(self, tmp_path: Path) -> None:
        with pytest.raises(AssertionError, match=r"page\.md.*Nope"):
            self._page(tmp_path).section("Nope")

    @pytest.mark.parametrize(
        ("language", "expected"),
        [
            ("console", ["## not a heading\n$ hscaffold --version"]),
            ("shell", ["pip install x"]),
            ("powershell", []),
        ],
    )
    def test_blocks_are_picked_by_language(self, tmp_path: Path, language: str, expected: List[str]) -> None:
        assert self._page(tmp_path).blocks(language) == expected

    def test_blocks_can_be_limited_to_a_section(self, tmp_path: Path) -> None:
        page = self._page(tmp_path)
        assert page.blocks("shell", "Second") == ["pip install x"]
        assert page.blocks("shell", "First") == []

    def test_links_are_listed_in_order(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).links() == ["other.md#top", "https://example.com/x"]

    def test_specification_paths_drop_the_anchor_and_skip_other_links(self, tmp_path: Path) -> None:
        url = f"{ManualPage.REPOSITORY_URL}docs/specs/02-functional/f05-tickets/README.md"
        page = self._page(tmp_path, f"# T\n\n[a]({url}#top) [b](other.md) [c]({ManualPage.REPOSITORY_URL}AGENT.md)\n")
        assert page.spec_paths() == ["docs/specs/02-functional/f05-tickets/README.md"]

    def test_a_broken_relative_link_is_reported(self, tmp_path: Path) -> None:
        assert self._page(tmp_path).missing_targets() == ["other.md#top"]

    def test_an_existing_relative_link_is_not_reported(self, tmp_path: Path) -> None:
        (tmp_path / "other.md").write_text("# Other\n", encoding="utf-8")
        assert self._page(tmp_path).missing_targets() == []

    def test_a_broken_repository_url_is_reported(self, tmp_path: Path) -> None:
        url = f"{ManualPage.REPOSITORY_URL}docs/specs/no/such/page.md"
        assert self._page(tmp_path, f"# T\n\n[x]({url})\n").missing_targets() == [url]

    def test_an_existing_repository_url_with_an_anchor_is_not_reported(self, tmp_path: Path) -> None:
        url = f"{ManualPage.REPOSITORY_URL}docs/specs/README.md#top"
        assert self._page(tmp_path, f"# T\n\n[x]({url})\n").missing_targets() == []

    @pytest.mark.parametrize("target", ["https://example.com/a", "mailto:a@b.c", "#anchor"])
    def test_external_and_anchor_targets_are_ignored(self, tmp_path: Path, target: str) -> None:
        assert self._page(tmp_path, f"# T\n\n[x]({target})\n").missing_targets() == []

    def test_every_page_of_the_manual_but_its_readme_is_listed_by_name(self) -> None:
        names = [page.name for page in ManualPage.every()]
        assert "index.md" in names
        assert "README.md" not in names
        assert names == sorted(names)
