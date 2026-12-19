from __future__ import annotations

import hashlib
from pathlib import Path

from hscaffold.model.module.spec.change.item.item import SpecChangeItem
from hscaffold.module.spec.change.page.page import SpecChangePage
from hscaffold.module.spec.tree.document.document import SpecDocument

BREADCRUMB = "🏠 [Home](../../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F4-05 Change proposal"
BODY = "# 🗃️ E-F4-05 Change proposal\n\n**Status:** 🔄 proposed\n\n## Purpose\n\nThe statement."
FOOTER = "---\n\n⬅️ [E-F4-04 Glossary term](e-f4-04.md) · ⬆️ [Up](README.md) · ➡️ [E-F4-06 Question](e-f4-06.md)\n"
TEXT = f"{BREADCRUMB}\n\n{BODY}\n\n{FOOTER}"


def a_document(text: str = TEXT) -> SpecDocument:
    return SpecDocument(Path("/specs/data/e-f4-05.md"), "data/e-f4-05.md", text)


class TestPage:
    def test_the_body_excludes_the_breadcrumb_and_the_footer(self) -> None:
        assert SpecChangePage().body(a_document()) == BODY

    def test_the_digest_is_the_sha256_of_the_body(self) -> None:
        expected = "sha256:" + hashlib.sha256(BODY.encode("utf-8")).hexdigest()
        assert SpecChangePage().digest(a_document()) == expected

    def test_the_digest_is_the_same_after_the_footer_changes(self) -> None:
        other = TEXT.replace("e-f4-06.md", "e-f4-07.md").replace("E-F4-06 Question", "E-F4-07 Other")
        assert SpecChangePage().digest(a_document(other)) == SpecChangePage().digest(a_document())

    def test_the_digest_differs_after_the_statement_changes(self) -> None:
        other = TEXT.replace("The statement.", "Another statement.")
        assert SpecChangePage().digest(a_document(other)) != SpecChangePage().digest(a_document())

    def test_replacing_keeps_the_text_outside_the_body(self) -> None:
        item = SpecChangeItem(id="E-F4-05", text=BODY.replace("The statement.", "A new statement."))
        result = SpecChangePage().replaced(a_document(), item)
        assert result == TEXT.replace("The statement.", "A new statement.")

    def test_replacing_with_a_new_title_relabels_the_breadcrumb(self) -> None:
        item = SpecChangeItem(id="E-F4-05", text=BODY.replace("Change proposal", "Change delta"))
        result = SpecChangePage().replaced(a_document(), item)
        assert result == TEXT.replace("Change proposal", "Change delta")

    def test_withdrawing_changes_only_the_status_line(self) -> None:
        result = SpecChangePage().withdrawn(a_document())
        assert result == TEXT.replace("**Status:** 🔄 proposed", f"**Status:** {SpecChangePage.WITHDRAWN}")

    def test_withdrawing_a_page_with_no_status_adds_the_line_below_the_heading(self) -> None:
        text = TEXT.replace("**Status:** 🔄 proposed\n\n", "")
        lines = SpecChangePage().withdrawn(a_document(text)).split("\n")
        heading = lines.index("# 🗃️ E-F4-05 Change proposal")
        assert lines[heading + 2] == f"**Status:** {SpecChangePage.WITHDRAWN}"
        assert "## Purpose" in lines

    def test_relabelling_changes_only_the_label_of_the_link_to_the_file(self) -> None:
        result = SpecChangePage().relabelled(TEXT, "e-f4-06.md", "E-F4-06 Renamed")
        assert result == TEXT.replace("[E-F4-06 Question]", "[E-F4-06 Renamed]")

    def test_relabelling_with_no_link_to_the_file_changes_nothing(self) -> None:
        assert SpecChangePage().relabelled(TEXT, "missing.md", "Label") == TEXT
