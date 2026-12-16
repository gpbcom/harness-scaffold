from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.module.spec.check.document.document import SpecDocument


class TestDocument:
    def _doc(self, text: str, relative: str = "02-functional/page.md") -> SpecDocument:
        return SpecDocument(Path("/specs") / relative, relative, text)

    def test_the_constants_name_the_readme_and_the_contents_heading(self) -> None:
        assert SpecDocument.README == "README.md"
        assert SpecDocument.CONTENTS == "## Contents"

    def test_the_lines_come_without_their_endings_and_the_masked_text_keeps_the_length(self) -> None:
        text = "# T\r\nline `code` here\n```\nfenced\n```\n<!-- note\nmore -->\nend\n"
        document = self._doc(text)
        assert document.lines[0] == "# T"
        assert document.lines[1] == "line `code` here"
        assert len(document.masked) == len(text)
        assert document.masked.count("\n") == text.count("\n")
        assert "code" not in document.masked
        assert "fenced" not in document.masked
        assert "note" not in document.masked
        assert "end" in document.masked

    @pytest.mark.parametrize(
        ("relative", "expected"),
        [("README.md", True), ("02-functional/f04/README.md", True), ("uc-f4-01-a.md", False), ("README.md.md", False)],
    )
    def test_a_readme_is_recognised_by_its_file_name(self, relative: str, expected: bool) -> None:
        assert self._doc("# T\n", relative).is_readme is expected

    def test_the_title_and_its_line(self) -> None:
        document = self._doc("[Home](a.md) › Page\n\n# My page  \n\n## Why\n")
        assert document.title() == "My page"
        assert document.title_line == 3

    def test_a_page_without_a_title_has_no_title_and_the_title_line_is_one(self) -> None:
        document = self._doc("just text\n## Why\n")
        assert document.title() is None
        assert document.title_line == 1

    def test_headings_inside_code_and_comments_are_ignored_and_line_numbers_stay_right(self) -> None:
        text = "# Title\n```\n# not one\n## nor this\n```\n<!--\n## hidden\n-->\n## Real\n### Deep\n"
        assert self._doc(text).headings() == [(1, 1, "Title"), (9, 2, "Real"), (10, 3, "Deep")]

    def test_a_heading_after_a_multi_line_fence_has_the_right_line(self) -> None:
        document = self._doc("```python\na\nb\nc\n```\n# After\n")
        assert document.headings() == [(6, 1, "After")]
        assert document.title_line == 6

    def test_an_inline_code_span_hides_a_link_and_an_id(self) -> None:
        document = self._doc("# T\n\nSee `[x](gone.md)` and `UC-F4-03` but [y](kept.md) UC-F4-04.\n")
        assert document.links() == [(3, "kept.md")]
        assert [text for _, text in document.matches(r"UC-F4-\d+")] == ["UC-F4-04"]

    def test_links_inside_a_fence_are_ignored(self) -> None:
        document = self._doc("# T\n```\n[x](in-fence.md)\n```\n[y](out.md)\n")
        assert document.links() == [(5, "out.md")]

    @pytest.mark.parametrize(
        ("source", "target"),
        [
            ("[a](x.md)", "x.md"),
            ('[a](x.md "A title")', "x.md"),
            ("[a](x.md 'A title')", "x.md"),
            ("[a](<x y.md>)", "x y.md"),
            ("[a](x_(1).md)", "x_(1).md"),
            ("[a](x.md#anchor)", "x.md#anchor"),
            ("![alt](img/p.png)", "img/p.png"),
            ("[ref]: other.md", "other.md"),
            ('[ref]: other.md "Title"', "other.md"),
            ("[ref]: <a b.md>", "a b.md"),
        ],
    )
    def test_a_link_target_is_read_as_written_without_its_title_or_brackets(self, source: str, target: str) -> None:
        assert self._doc(f"# T\n\n{source}\n").links() == [(3, target)]

    def test_a_footnote_is_not_a_link(self) -> None:
        document = self._doc("# T\n\nText[^1].\n\n[^1]: A note.\n")
        assert document.links() == []

    def test_a_link_whose_text_spans_two_lines_is_found(self) -> None:
        document = self._doc("# T\n\nSee [the first\nsecond line](far.md) now.\n")
        targets = [target for _, target in document.links()]
        assert targets == ["far.md"]

    def test_matches_return_the_line_and_the_text_of_each_match_outside_code(self) -> None:
        document = self._doc("# T\nBR-F4-01 and BR-F4-02\n```\nBR-F4-03\n```\n<!-- BR-F4-04 -->\nBR-F4-05\n")
        assert document.matches(r"BR-F4-\d+") == [(2, "BR-F4-01"), (2, "BR-F4-02"), (7, "BR-F4-05")]

    def test_sections_hold_their_raw_body_up_to_the_next_level_one_or_two_heading(self) -> None:
        text = "# T\n\n## Why\nBecause.\n### Detail\nMore.\n\n## How\nLike so.\n"
        sections = self._doc(text).sections()
        assert [(line, heading) for line, heading, _ in sections] == [(3, "## Why"), (8, "## How")]
        assert sections[0][2].strip() == "Because.\n### Detail\nMore."
        assert sections[1][2].strip() == "Like so."

    def test_a_section_heading_is_right_stripped_as_written(self) -> None:
        assert self._doc("# T\n## Why   \nx\n").sections()[0][1] == "## Why"

    def test_a_heading_inside_a_fence_does_not_end_a_section(self) -> None:
        text = "# T\n## Why\nbefore\n```\n## fake\n```\nafter\n## Next\n"
        body = self._doc(text).sections()[0][2]
        assert "## fake" in body
        assert "after" in body

    def test_the_last_section_stops_before_the_footer(self) -> None:
        text = "# T\n\n## Last\nLast text.\n\n---\n\n[⬆️ Back](../README.md)\n"
        body = self._doc(text).sections()[0][2]
        assert body.startswith("Last text.")
        assert "⬆️" not in body

    def test_a_page_without_footer_or_breadcrumb_has_neither(self) -> None:
        document = self._doc("# T\n\n## Why\ntext\n")
        assert document.breadcrumb() is None
        assert document.footer() is None
        assert document.sections()[0][2].strip() == "text"

    def test_the_breadcrumb_is_the_first_line_when_it_comes_before_the_title_with_a_link(self) -> None:
        line = "[Home](../README.md) › Page"
        assert self._doc(f"\n{line}\n\n# T\n").breadcrumb() == line

    @pytest.mark.parametrize(
        "text",
        [
            "# T\n[Home](../README.md) › Page\n",
            "Home › Page\n\n# T\n",
            "[Home](../README.md) Page\n\n# T\n",
        ],
    )
    def test_a_first_line_that_is_no_breadcrumb_gives_none(self, text: str) -> None:
        assert self._doc(text).breadcrumb() is None

    def test_the_footer_is_the_last_line_after_a_rule_holding_an_up_arrow(self) -> None:
        footer = "[⬆️ Back](../README.md)"
        assert self._doc(f"# T\n\ntext\n\n---\n\n{footer}\n\n").footer() == footer

    @pytest.mark.parametrize(
        "text",
        [
            "# T\n\ntext\n\n[⬆️ Back](../README.md)\n",
            "# T\n\n---\n\n[Back](../README.md)\n",
            "# T\n\n---\n\n[⬆️ Back](../README.md)\n\nmore text\n",
        ],
    )
    def test_a_last_line_without_the_rule_or_the_arrow_is_no_footer(self, text: str) -> None:
        assert self._doc(text).footer() is None

    @pytest.mark.parametrize(
        ("heading", "anchor"),
        [
            ("# Plain title", "plain-title"),
            ("# 📏 BR-F4-01 One", "-br-f4-01-one"),
            ("## 🗃️ Entity", "-entity"),
            ("## [Docs](x.md) here", "docs-here"),
            ("## The `code` word", "the-code-word"),
            ("## Under_score, punctuation!", "under_score-punctuation"),
            ("## Two  spaces", "two--spaces"),
            ("## Trailing dash-", "trailing-dash-"),
        ],
    )
    def test_the_anchor_of_a_heading_follows_github(self, heading: str, anchor: str) -> None:
        assert anchor in self._doc(f"{heading}\n").anchors()

    def test_a_repeated_title_gets_a_numbered_anchor(self) -> None:
        anchors = self._doc("# Same\n## Same\n### Same\n").anchors()
        assert {"same", "same-1", "same-2"} <= anchors

    def test_html_anchors_add_their_id_and_name(self) -> None:
        anchors = self._doc('<a id="s10"></a>\n# T\n<a name="old"></a>\n').anchors()
        assert {"s10", "old", "t"} <= anchors

    def test_a_heading_inside_a_fence_has_no_anchor(self) -> None:
        assert "ghost" not in self._doc("# T\n```\n# ghost\n```\n").anchors()

    def test_a_mermaid_block_gives_its_stripped_lines_without_blank_ones_or_comments(self) -> None:
        text = (
            "# T\n\n## Flowchart\n\n```mermaid\nflowchart TD\n\n   A --> B\n%% a comment\n"
            "    %% indented comment\n```\n"
            "\n## Other\n```mermaid\nnot-here\n```\n"
        )
        assert self._doc(text).diagrams("## Flowchart") == [["flowchart TD", "A --> B"]]

    @pytest.mark.parametrize("body", ["", "\n\n", "%% only a comment\n%% another\n"])
    def test_an_empty_or_comment_only_mermaid_block_is_an_empty_list(self, body: str) -> None:
        text = f"# T\n## Flowchart\n```mermaid\n{body}```\n"
        assert self._doc(text).diagrams("## Flowchart") == [[]]

    def test_several_mermaid_blocks_of_a_section_come_in_order_and_other_fences_are_left_out(self) -> None:
        text = "# T\n## Seq\n```mermaid\na\n```\n```python\nb\n```\n```mermaid\nc\n```\n"
        blocks: List[List[str]] = self._doc(text).diagrams("## Seq")
        assert blocks == [["a"], ["c"]]

    def test_a_missing_section_has_no_diagram(self) -> None:
        assert self._doc("# T\n## Seq\n```mermaid\na\n```\n").diagrams("## Absent") == []
