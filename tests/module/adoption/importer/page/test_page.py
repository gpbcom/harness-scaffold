from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.importer.item.item import ImportItem
from hscaffold.module.adoption.importer.page.page import ImportedPage


class TestPage:
    PAGE = "# 📏 BR-F1-04 Login\n\n**Status:** ✅ specified\n\n## Statement\n\nOld statement.\n\n## Rationale\n\nWhy.\n"

    def _item(self, text: str = "Users log in.", source_id: str = "FR3") -> ImportItem:
        return ImportItem(source_id=source_id, kind="br", title="Login", text=text, file="docs/prd.md", line=12)

    def test_the_body_is_framed_by_the_start_and_end_markers(self) -> None:
        lines = ImportedPage().body(self._item()).splitlines()

        assert lines[0] == "<!-- hscaffold-import: FR3 -->"
        assert lines[-1] == "<!-- /hscaffold-import -->"

    def test_the_body_holds_the_text_marked_proposed_and_its_source(self) -> None:
        lines = ImportedPage().body(self._item()).splitlines()

        assert lines[1] == "Users log in. (Proposed)"
        assert lines[2] == "Source: `docs/prd.md`, line 12, source ID `FR3`."

    def test_the_proposed_mark_follows_the_last_line_of_a_text_that_spans_lines(self) -> None:
        lines = ImportedPage().body(self._item("First line.\nSecond line.")).splitlines()

        assert lines[1:3] == ["First line.", "Second line. (Proposed)"]

    def test_the_text_is_put_after_the_first_second_level_heading(self) -> None:
        item = self._item()

        lines = ImportedPage().filled(self.PAGE, item).splitlines()

        heading = lines.index("## Statement")
        assert lines[heading + 1] == ""
        assert lines[heading + 2] == "<!-- hscaffold-import: FR3 -->"
        end = lines.index("<!-- /hscaffold-import -->")
        assert lines[end + 1] == ""
        assert lines[end + 2] == "Old statement."

    def test_every_heading_is_kept(self) -> None:
        text = ImportedPage().filled(self.PAGE, self._item())

        headings = [line for line in text.splitlines() if line.startswith("#")]
        assert headings == [line for line in self.PAGE.splitlines() if line.startswith("#")]

    def test_filling_twice_changes_nothing_more(self) -> None:
        pages = ImportedPage()
        item = self._item()

        once = pages.filled(self.PAGE, item)

        assert pages.filled(once, item) == once

    def test_a_changed_item_replaces_the_previous_block(self) -> None:
        pages = ImportedPage()
        once = pages.filled(self.PAGE, self._item())

        twice = pages.filled(once, self._item("Users log in with a code."))

        assert "Users log in. (Proposed)" not in twice
        assert "Users log in with a code. (Proposed)" in twice
        assert twice.count("<!-- hscaffold-import: FR3 -->") == 1
        assert twice.count("<!-- /hscaffold-import -->") == 1
        assert "Old statement." in twice

    @pytest.mark.parametrize(
        ("text", "expected"),
        [("Users log in.", True), ("Users log in with a code.", False)],
        ids=["same-item", "changed-item"],
    )
    def test_a_page_is_current_when_filling_it_changes_nothing(self, text: str, expected: bool) -> None:
        pages = ImportedPage()
        page = pages.filled(self.PAGE, self._item())

        assert pages.is_current(page, self._item(text)) is expected

    def test_a_page_never_filled_is_not_current(self) -> None:
        assert ImportedPage().is_current(self.PAGE, self._item()) is False
