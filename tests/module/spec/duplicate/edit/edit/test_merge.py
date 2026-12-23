from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# First-party imports
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.module.spec.duplicate.edit.edit import DuplicateEdits
from tests.module.spec.duplicate.edit.edit.helpers import (
    CAPABILITY,
    KEPT,
    MERGED,
    OTHER_CAPABILITY,
    OTHER_USE_CASE,
    USE_CASE,
    a_pair,
    a_tree,
    the_two_entities,
)


class TestMergeEdits:
    def _lines(self, edits: List[ClarificationEdit]) -> List[Tuple[str, int, str]]:
        return [(edit.page, edit.line, edit.after) for edit in edits]

    def test_each_citing_line_is_moved_to_the_page_kept(self, tmp_path: Path) -> None:
        text = (
            "# UC-F4-01 Buy\n\n"
            "The E-F4-02 pays.\n"
            "Nothing is cited here.\n"
            "See [E-F4-02](../data/e-f4-02-customers.md) and E-F4-02 again.\n"
        )
        edits = DuplicateEdits(a_tree(tmp_path, {**the_two_entities(), USE_CASE: text})).merge(a_pair())
        assert self._lines(edits) == [
            (USE_CASE, 3, "The E-F4-01 pays."),
            (USE_CASE, 5, "See [E-F4-01](../data/e-f4-01-customer.md) and E-F4-01 again."),
        ]
        assert [edit.before for edit in edits] == [text.split("\n")[2], text.split("\n")[4]]

    def test_a_link_from_another_capability_is_relative_to_the_citing_page(self, tmp_path: Path) -> None:
        target = "../../f04-specifications/data/e-f4-02-customers.md"
        text = f"# UC-F5-01 Report\n\n- [the customers]({target}) (E-F4-02)\n"
        edits = DuplicateEdits(a_tree(tmp_path, {**the_two_entities(), OTHER_USE_CASE: text})).merge(a_pair())
        assert self._lines(edits) == [
            (OTHER_USE_CASE, 3, "- [the customers](../../f04-specifications/data/e-f4-01-customer.md) (E-F4-01)")
        ]

    def test_a_page_merged_away_from_another_folder_gives_the_link_of_the_page_kept(self, tmp_path: Path) -> None:
        merged = f"{OTHER_CAPABILITY}/data/e-f5-01-customers.md"
        pages = {
            KEPT: "# E-F4-01 Customer\n",
            merged: "# E-F5-01 Customers\n",
            USE_CASE: "# UC-F4-01 Buy\n\n[E-F5-01](../../f05-reports/data/e-f5-01-customers.md) pays.\n",
        }
        edits = DuplicateEdits(a_tree(tmp_path, pages)).merge(a_pair(second=merged, second_id="E-F5-01"))
        assert self._lines(edits) == [(USE_CASE, 3, "[E-F4-01](../data/e-f4-01-customer.md) pays.")]

    def test_a_citing_line_of_the_page_kept_is_moved_too(self, tmp_path: Path) -> None:
        pages = {**the_two_entities(), KEPT: "# E-F4-01 Customer\n\nAlso known as E-F4-02.\n"}
        edits = DuplicateEdits(a_tree(tmp_path, pages)).merge(a_pair())
        assert self._lines(edits) == [(KEPT, 3, "Also known as E-F4-01.")]

    def test_the_edits_are_sorted_by_page_then_line(self, tmp_path: Path) -> None:
        rule = f"{CAPABILITY}/business-rules/br-f4-01-pay.md"
        pages = {
            **the_two_entities(),
            OTHER_USE_CASE: "# UC-F5-01 Report\n\nE-F4-02\n",
            USE_CASE: "# UC-F4-01 Buy\n\nE-F4-02\n\n\n\n\n\n\nE-F4-02\n",
            rule: "# BR-F4-01 Pay\n\nE-F4-02\n",
        }
        edits = DuplicateEdits(a_tree(tmp_path, pages)).merge(a_pair())
        assert [(edit.page, edit.line) for edit in edits] == [
            (rule, 3),
            (USE_CASE, 3),
            (USE_CASE, 10),
            (OTHER_USE_CASE, 3),
        ]

    def test_only_the_citation_of_the_page_merged_away_changes(self, tmp_path: Path) -> None:
        text = "# UC-F4-01 Buy\n\nE-F4-02, E-F4-020 and E-F4-03 with BR-F4-02.\nOnly E-F4-020 here.\n"
        edits = DuplicateEdits(a_tree(tmp_path, {**the_two_entities(), USE_CASE: text})).merge(a_pair())
        assert self._lines(edits) == [(USE_CASE, 3, "E-F4-01, E-F4-020 and E-F4-03 with BR-F4-02.")]

    def test_an_id_written_as_code_is_no_citation(self, tmp_path: Path) -> None:
        text = "# UC-F4-01 Buy\n\nThe text `E-F4-02` is code.\n"
        edits = DuplicateEdits(a_tree(tmp_path, {**the_two_entities(), USE_CASE: text})).merge(a_pair())
        assert edits == []

    def test_the_page_merged_away_is_not_edited_and_nothing_is_written(self, tmp_path: Path) -> None:
        pages = {**the_two_entities(), USE_CASE: "# UC-F4-01 Buy\n\nThe E-F4-02 pays.\n"}
        edits = DuplicateEdits(a_tree(tmp_path, pages)).merge(a_pair())
        assert [edit.page for edit in edits] == [USE_CASE]
        for relative, text in pages.items():
            assert (tmp_path / relative).read_text(encoding="utf-8") == text
        assert (tmp_path / MERGED).is_file()

    def test_nothing_citing_the_page_merged_away_gives_no_edit(self, tmp_path: Path) -> None:
        pages = {**the_two_entities(), USE_CASE: "# UC-F4-01 Buy\n\nThe E-F4-01 pays.\n"}
        assert DuplicateEdits(a_tree(tmp_path, pages)).merge(a_pair()) == []
