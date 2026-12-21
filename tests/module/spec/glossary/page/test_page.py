from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.module.spec.glossary.exception import SEGlossaryUnreadable
from hscaffold.module.spec.glossary.page.page import GlossaryPage
from hscaffold.module.spec.tree.tree import SpecTree

TABLE = """# Glossary

| Term | Definition | Also called |
| --- | --- | --- |
| `Hand-off` | A patch given on. | handoff, , hand off |
| 🔹 Worktree | A clean tree. |  |
"""


class TestGlossaryPage:
    def _write(self, tmp_path: Path, text: str, page: Optional[str] = None) -> GlossaryPage:
        relative = page or GlossaryPage.DEFAULT_PAGE
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return GlossaryPage(SpecTree(tmp_path), page)

    def test_exists_is_true_for_the_default_page(self, tmp_path: Path) -> None:
        assert self._write(tmp_path, TABLE).exists() is True

    def test_exists_is_false_without_the_page(self, tmp_path: Path) -> None:
        assert GlossaryPage(SpecTree(tmp_path)).exists() is False

    def test_a_page_given_to_the_constructor_is_used(self, tmp_path: Path) -> None:
        page = self._write(tmp_path, TABLE, "terms/words.md")
        assert page.page == "terms/words.md"
        assert page.exists() is True
        assert [term.term for _, term in page.rows()] == ["Hand-off", "Worktree"]

    def test_rows_give_lines_terms_and_cleaned_cells(self, tmp_path: Path) -> None:
        rows = self._write(tmp_path, TABLE).rows()
        assert [line for line, _ in rows] == [5, 6]
        first, second = rows[0][1], rows[1][1]
        assert first.term == "Hand-off"
        assert first.definition == "A patch given on."
        assert first.aliases == ["handoff", "hand off"]
        assert first.pages == []
        assert second.term == "Worktree"
        assert second.aliases == []

    def test_a_table_with_no_alias_column_gives_no_aliases(self, tmp_path: Path) -> None:
        text = "| Term | Definition |\n| --- | --- |\n| Scope | A part. |\n"
        rows = self._write(tmp_path, text).rows()
        assert rows[0][1].aliases == []

    def test_duplicate_rows_are_kept(self, tmp_path: Path) -> None:
        text = "| Term | Definition |\n| --- | --- |\n| Scope | A part. |\n| Scope | Again. |\n"
        assert [line for line, _ in self._write(tmp_path, text).rows()] == [3, 4]

    def test_header_cells_are_matched_ignoring_case(self, tmp_path: Path) -> None:
        text = "| TERM | definition |\n| --- | --- |\n| Scope | A part. |\n"
        assert len(self._write(tmp_path, text).rows()) == 1

    def test_the_first_matching_table_is_used(self, tmp_path: Path) -> None:
        text = (
            "| Name | Value |\n| --- | --- |\n| x | y |\n\n"
            "| Term | Definition |\n| --- | --- |\n| First | One. |\n\n"
            "| Term | Definition |\n| --- | --- |\n| Second | Two. |\n"
        )
        assert [term.term for _, term in self._write(tmp_path, text).rows()] == ["First"]

    def test_the_rows_stop_at_the_first_line_outside_the_table(self, tmp_path: Path) -> None:
        text = "| Term | Definition |\n| --- | --- |\n| A | One. |\nText.\n| B | Two. |\n"
        assert [term.term for _, term in self._write(tmp_path, text).rows()] == ["A"]

    def test_a_missing_page_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEGlossaryUnreadable):
            GlossaryPage(SpecTree(tmp_path)).rows()

    def test_a_page_with_no_term_and_definition_table_is_unreadable(self, tmp_path: Path) -> None:
        page = self._write(tmp_path, "| Name | Value |\n| --- | --- |\n| a | b |\n")
        with pytest.raises(SEGlossaryUnreadable):
            page.rows()

    def test_a_row_with_an_empty_definition_is_unreadable(self, tmp_path: Path) -> None:
        page = self._write(tmp_path, "| Term | Definition |\n| --- | --- |\n| Scope |  |\n")
        with pytest.raises(SEGlossaryUnreadable):
            page.rows()

    def test_a_page_that_is_not_utf8_is_unreadable(self, tmp_path: Path) -> None:
        path = tmp_path / GlossaryPage.DEFAULT_PAGE
        path.parent.mkdir(parents=True)
        path.write_bytes(b"\xff\xfe\x00bad")
        with pytest.raises(SEGlossaryUnreadable):
            GlossaryPage(SpecTree(tmp_path)).document()

    def test_exceptions_lists_the_normalised_bullets(self, tmp_path: Path) -> None:
        text = TABLE + "\n## Exceptions\n\n- Scopes\n* Hand-Off\n- \n\nProse.\n\n## Other\n\n- Ignored\n"
        assert self._write(tmp_path, text).exceptions() == ["scope", "hand off"]

    def test_exceptions_is_empty_without_the_section(self, tmp_path: Path) -> None:
        assert self._write(tmp_path, TABLE + "\n## Other\n\n- Item\n").exceptions() == []

    @pytest.mark.parametrize("heading", ["## Ordinary words, Exceptions", "## Exceptions"])
    def test_a_heading_ending_with_exceptions_opens_the_section(self, tmp_path: Path, heading: str) -> None:
        names: List[str] = self._write(tmp_path, TABLE + f"\n{heading}\n\n- Word\n").exceptions()
        assert names == ["word"]

    def test_exceptions_of_a_missing_page_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEGlossaryUnreadable):
            GlossaryPage(SpecTree(tmp_path)).exceptions()
