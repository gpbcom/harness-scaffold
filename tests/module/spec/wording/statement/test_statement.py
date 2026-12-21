from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.wording.statement.statement import SpecStatementReader


class TestSpecStatementReader:
    def _read(self, text: str) -> List[Tuple[int, str]]:
        document = SpecDocument(Path("/specs/02-functional/page.md"), "02-functional/page.md", text)
        return SpecStatementReader().statements(document)

    def test_two_sentences_of_one_paragraph_are_two_statements_on_their_lines(self) -> None:
        text = "# Title\n\nFirst one is here. Second one follows.\nThird one is next.\n"
        assert self._read(text) == [
            (3, "First one is here."),
            (3, "Second one follows."),
            (4, "Third one is next."),
        ]

    def test_a_sentence_over_two_lines_is_one_statement_on_its_first_line(self) -> None:
        text = "# Title\n\nA sentence that runs\nover two lines.\n"
        assert self._read(text) == [(3, "A sentence that runs over two lines.")]

    def test_each_list_item_is_its_own_paragraph(self) -> None:
        text = "# Title\n\n- first item\n- second item\n1. numbered item\n"
        assert self._read(text) == [(3, "first item"), (4, "second item"), (5, "numbered item")]

    def test_a_quote_marker_is_removed(self) -> None:
        assert self._read("# Title\n\n> A quoted sentence.\n") == [(3, "A quoted sentence.")]

    def test_headings_give_no_statement(self) -> None:
        text = "# Title\n\n## Section heading\n\nBody text.\n"
        assert self._read(text) == [(5, "Body text.")]

    def test_table_rows_give_no_statement(self) -> None:
        text = "# Title\n\n| a | b |\n|---|---|\n| one | two |\n\nAfter the table.\n"
        assert self._read(text) == [(7, "After the table.")]

    def test_blank_lines_split_paragraphs_and_give_no_statement(self) -> None:
        text = "# Title\n\nFirst paragraph\n\n\nSecond paragraph\n"
        assert self._read(text) == [(3, "First paragraph"), (6, "Second paragraph")]

    def test_fenced_code_blocks_give_no_statement(self) -> None:
        text = "# Title\n\n```python\nsecret_code = 1\n```\n\nProse here.\n"
        assert self._read(text) == [(7, "Prose here.")]

    def test_html_comments_give_no_statement(self) -> None:
        text = "# Title\n\n<!-- hidden comment -->\n\nProse here.\n"
        assert self._read(text) == [(5, "Prose here.")]

    def test_inline_code_gives_no_statement_text(self) -> None:
        statements = self._read("# Title\n\nUse `hidden_name` now.\n")
        assert len(statements) == 1
        assert "hidden_name" not in statements[0][1]
        assert statements[0][1].startswith("Use")

    def test_the_breadcrumb_and_the_footer_give_no_statement(self) -> None:
        breadcrumb = "[Home](../README.md) › Page"
        footer = "⬆️ [Up](README.md)"
        text = f"{breadcrumb}\n\n# Title\n\nBody text.\n\n---\n\n{footer}\n"
        statements = self._read(text)
        assert (5, "Body text.") in statements
        assert all(breadcrumb not in found and "Up" not in found for _, found in statements)
        assert all("Home" not in found for _, found in statements)

    def test_a_link_counts_as_its_text(self) -> None:
        text = "# Title\n\nSee [the other page](other/page.md) for more.\n"
        assert self._read(text) == [(3, "See the other page for more.")]

    def test_a_page_without_prose_gives_no_statement(self) -> None:
        assert self._read("# Title\n") == []

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("", 0),
            ("one two three", 3),
            ("a - b", 2),
            ("| a | b |", 2),
            ("  spaced   out  ", 2),
            ("R2 D3 42", 3),
            ("- | --", 0),
        ],
    )
    def test_words_counts_the_tokens_that_hold_a_letter_or_a_digit(self, text: str, expected: int) -> None:
        assert SpecStatementReader().words(text) == expected
