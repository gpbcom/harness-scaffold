from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.specs.models.spec_id_citation import SpecIdCitation
from bootstrap_harness.specs.models.spec_id_file import SpecIdFile
from bootstrap_harness.specs.spec_id_index import SpecIdIndex
from bootstrap_harness.specs.spec_id_scanner import SpecIdScanner
from tests.harness.check_ticket.helpers import DECISION, USE_CASE, build_root


class TestSpecIdScanner:
    def scan(self, root: Path, text: str, name: str = "note.md") -> SpecIdFile:
        target = root / name
        target.write_text(text, encoding="utf-8")
        return SpecIdScanner(SpecIdIndex(root)).scan(target)

    def test_a_citation_carries_its_line_column_text_id_and_page(self, tmp_path: Path) -> None:
        result = self.scan(build_root(tmp_path), "one\nsee UC-F06-01 now\n")
        assert result.citations == [SpecIdCitation(2, 4, "UC-F06-01", "UC-F6-01", USE_CASE)]

    def test_an_id_with_no_page_has_no_page(self, tmp_path: Path) -> None:
        result = self.scan(build_root(tmp_path), "BR-F9-99\n")
        assert result.citations == [SpecIdCitation(1, 0, "BR-F9-99", "BR-F9-99", None)]

    def test_two_ids_on_one_line_come_in_column_order(self, tmp_path: Path) -> None:
        result = self.scan(build_root(tmp_path), "D438 then UC-F6-01\n")
        assert [(item.column, item.spec_id) for item in result.citations] == [(0, "D438"), (10, "UC-F6-01")]

    def test_citations_come_in_line_then_column_order(self, tmp_path: Path) -> None:
        result = self.scan(build_root(tmp_path), "x D438\nUC-F6-01 D438\n")
        assert [(item.line, item.column) for item in result.citations] == [(1, 2), (2, 0), (2, 9)]

    @pytest.mark.parametrize("text", ["T1.07 and T0.03\n", "no id here\n", "", "UC-F6-01x\n", "XD438\n"])
    def test_ticket_ids_and_words_that_are_no_id_are_left_out(self, tmp_path: Path, text: str) -> None:
        assert self.scan(build_root(tmp_path), text).citations == []

    def test_the_path_is_relative_to_the_root_in_posix_form(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        assert self.scan(root, "", "note.md").path == "note.md"

    def test_a_file_outside_the_root_keeps_its_path_as_given(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        outside = tmp_path / "outside.md"
        outside.write_text("D438\n", encoding="utf-8")
        result = SpecIdScanner(SpecIdIndex(root)).scan(outside)
        assert result.path == str(outside)
        assert result.citations[0].page == DECISION

    def test_a_file_named_after_a_page_carries_its_id(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        result = SpecIdScanner(SpecIdIndex(root)).scan(root / USE_CASE)
        assert result.spec_id == "UC-F6-01"

    def test_a_file_named_after_no_page_has_no_id(self, tmp_path: Path) -> None:
        assert self.scan(build_root(tmp_path), "D438\n").spec_id is None

    def test_a_missing_file_raises_os_error(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            SpecIdScanner(SpecIdIndex(build_root(tmp_path))).scan(tmp_path / "missing.md")
