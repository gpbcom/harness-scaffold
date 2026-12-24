from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem
from hscaffold.module.spec.coverage.file.file import SpecCoverageFile
from hscaffold.module.spec.exception import SESpecCoverageUnreadable
from tests.module.spec.check.helpers import CheckProject

FOLDER = "docs/harness/retro-specs"
HEADER = "| Kind | Item | Evidence | Covered by |\n| --- | --- | --- | --- |\n"


def _route(name: str = "POST /v1/imports", file: str = "src/api/imports.py", line: int = 42) -> SpecInventoryItem:
    return SpecInventoryItem(kind=CodeItemKind.ROUTE, name=name, file=file, line=line, pack="python")


def _job(name: str = "nightly", file: str = "src/jobs/nightly.py", line: int = 7) -> SpecInventoryItem:
    return SpecInventoryItem(kind=CodeItemKind.JOB, name=name, file=file, line=line, pack="python")


def _screen(route: str = "/imports", line: int = 3) -> SpecInventoryItem:
    return SpecInventoryItem(
        kind=CodeItemKind.SCREEN, name=f"{route} (Proposed)", file="src/screens/imports.vue", line=line, pack="vue"
    )


class TestFile:
    def _file(self, tmp_path: Path, owner: str = "F3") -> SpecCoverageFile:
        return SpecCoverageFile(CheckProject(tmp_path).root, FOLDER, owner)

    def _text(self, coverage: SpecCoverageFile) -> str:
        return coverage.path.read_text(encoding="utf-8")

    def test_the_path_is_below_the_coverage_folder_of_the_retro_folder_and_relative_has_slashes(
        self, tmp_path: Path
    ) -> None:
        coverage = self._file(tmp_path)
        assert coverage.path == coverage.path.parents[4] / FOLDER / "coverage" / "F3.md"
        assert coverage.relative == f"{FOLDER}/coverage/F3.md"

    def test_a_file_that_was_never_written_does_not_exist_and_has_no_rows(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        assert coverage.exists() is False
        assert coverage.rows() == []

    def test_the_text_of_a_new_file_is_exact(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        added = coverage.write([_route(), _job()], [CodeItemKind.ROUTE, CodeItemKind.JOB])
        assert added == 2
        assert self._text(coverage) == (
            "# Coverage of F3\n\n"
            "**Scanned:** route, job\n\n"
            "**Not scanned:** event, state, screen\n\n"
            + HEADER
            + "| route | POST /v1/imports | [src/api/imports.py#L42](../../../../src/api/imports.py#L42) |  |\n"
            "| job | nightly | [src/jobs/nightly.py#L7](../../../../src/jobs/nightly.py#L7) |  |\n"
        )

    def test_the_evidence_link_leads_to_the_source_file_from_the_coverage_file(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        source = coverage.path.parents[4] / "src" / "api" / "imports.py"
        source.parent.mkdir(parents=True)
        source.write_text("x = 1\n", encoding="utf-8")
        coverage.write([_route()], [CodeItemKind.ROUTE])
        link = self._text(coverage).split("](")[1].split("#L42)")[0]
        assert (coverage.path.parent / link).resolve() == source.resolve()

    def test_no_scanned_kind_and_all_scanned_kinds_are_written_as_none(self, tmp_path: Path) -> None:
        empty = self._file(tmp_path, "A")
        empty.write([], [])
        assert "**Scanned:** none\n\n**Not scanned:** route, job, event, state, screen\n" in self._text(empty)
        (tmp_path / "second").mkdir()
        full = self._file(tmp_path / "second", "B")
        full.write(
            [],
            [CodeItemKind.ROUTE, CodeItemKind.JOB, CodeItemKind.EVENT, CodeItemKind.STATE, CodeItemKind.SCREEN],
        )
        assert "**Not scanned:** none\n" in self._text(full)

    def test_the_rows_read_back_what_was_written_with_their_lines(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        coverage.write([_route(), _job()], [CodeItemKind.ROUTE, CodeItemKind.JOB])
        rows = coverage.rows()
        assert [(row.kind, row.item, row.file, row.evidence_line, row.covered_by) for row in rows] == [
            ("route", "POST /v1/imports", "src/api/imports.py", 42, ""),
            ("job", "nightly", "src/jobs/nightly.py", 7, ""),
        ]
        assert [row.row_line for row in rows] == [9, 10]

    def test_a_second_write_with_the_same_items_leaves_the_bytes_unchanged(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        coverage.write([_route()], [CodeItemKind.ROUTE])
        before = coverage.path.read_bytes()
        mtime = coverage.path.stat().st_mtime_ns
        assert coverage.write([_route()], [CodeItemKind.ROUTE]) == 0
        assert coverage.path.read_bytes() == before
        assert coverage.path.stat().st_mtime_ns == mtime

    def test_two_items_with_the_same_kind_name_and_file_are_one_row(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        assert coverage.write([_route(line=1), _route(line=2)], [CodeItemKind.ROUTE]) == 1
        assert len(coverage.rows()) == 1

    def test_a_new_item_adds_one_row_at_the_end_and_keeps_filled_cells_and_added_text(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        coverage.write([_route()], [CodeItemKind.ROUTE])
        text = self._text(coverage)
        text = text.replace("\n| Kind |", "\nA note a person wrote.\n\n| Kind |", 1)
        text = text.replace("#L42) |  |", "#L42) | UC-F4-01, BR-F4-01 |", 1)
        coverage.path.write_text(text, encoding="utf-8")
        assert coverage.write([_route(), _job()], [CodeItemKind.ROUTE]) == 1
        after = self._text(coverage)
        assert after.startswith(text)
        assert after.endswith("| job | nightly | [src/jobs/nightly.py#L7](../../../../src/jobs/nightly.py#L7) |  |\n")
        assert "A note a person wrote." in after
        assert [row.covered_by for row in coverage.rows()] == ["UC-F4-01, BR-F4-01", ""]

    def test_a_write_refreshes_the_two_scanned_lines_and_nothing_else(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        coverage.write([_route()], [CodeItemKind.ROUTE])
        before = self._text(coverage).splitlines()
        assert coverage.write([_route()], [CodeItemKind.ROUTE, CodeItemKind.JOB]) == 0
        after = self._text(coverage).splitlines()
        assert after[2] == "**Scanned:** route, job"
        assert after[4] == "**Not scanned:** event, state, screen"
        assert after[:2] == before[:2]
        assert after[5:] == before[5:]

    def test_a_name_with_a_pipe_round_trips(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        coverage.write([_route(name="GET /a|b")], [CodeItemKind.ROUTE])
        assert "| route | GET /a\\|b |" in self._text(coverage)
        assert [row.item for row in coverage.rows()] == ["GET /a|b"]
        assert coverage.write([_route(name="GET /a|b")], [CodeItemKind.ROUTE]) == 0

    def test_a_gap_item_keeps_a_row_of_kind_unreadable(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        gap = SpecInventoryItem(kind=CodeItemKind.GAP, name="broken.py", file="src/broken.py", line=1, pack="python")
        assert coverage.write([gap], [CodeItemKind.ROUTE]) == 1
        assert "| unreadable | broken.py |" in self._text(coverage)
        assert [row.kind for row in coverage.rows()] == [CodeItemKind.GAP]

    @pytest.mark.parametrize(
        "text",
        [
            "# Coverage of F3\n\nno table at all\n",
            "# Coverage of F3\n\n| Kind | Item |\n| --- | --- |\n| route | x |\n",
            "# Coverage of F3\n\n" + HEADER + "| route | only two |\n",
            "# Coverage of F3\n\n" + HEADER + "| route | x | not a link |  |\n",
        ],
    )
    def test_a_damaged_table_raises_unreadable(self, tmp_path: Path, text: str) -> None:
        coverage = self._file(tmp_path)
        coverage.path.parent.mkdir(parents=True)
        coverage.path.write_text(text, encoding="utf-8")
        with pytest.raises(SESpecCoverageUnreadable):
            coverage.rows()

    def test_a_file_that_is_not_utf8_raises_unreadable(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        coverage.path.parent.mkdir(parents=True)
        coverage.path.write_bytes(b"# Coverage \xff\xfe\n")
        with pytest.raises(SESpecCoverageUnreadable):
            coverage.rows()

    def test_a_write_over_a_damaged_file_raises_unreadable_and_changes_nothing(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        coverage.path.parent.mkdir(parents=True)
        coverage.path.write_bytes(b"\xff\xfe")
        with pytest.raises(SESpecCoverageUnreadable):
            coverage.write([_route()], [CodeItemKind.ROUTE])
        assert coverage.path.read_bytes() == b"\xff\xfe"

    def test_kinds_are_listed_in_the_given_order(self, tmp_path: Path) -> None:
        items: List[SpecInventoryItem] = []
        coverage = self._file(tmp_path)
        coverage.write(items, [CodeItemKind.STATE, CodeItemKind.ROUTE])
        assert "**Scanned:** state, route\n" in self._text(coverage)

    def _screens(self, tmp_path: Path) -> SpecCoverageFile:
        coverage = self._file(tmp_path)
        coverage.write([_route(), _screen(), _screen("/reports")], [CodeItemKind.ROUTE, CodeItemKind.SCREEN])
        return coverage

    def test_cover_fills_the_empty_cell_of_a_screen_row_and_changes_no_other_byte(self, tmp_path: Path) -> None:
        coverage = self._screens(tmp_path)
        text = self._text(coverage).replace("\n| Kind |", "\nA note a person wrote.\n\n| Kind |", 1)
        coverage.path.write_bytes(text.encode("utf-8"))
        before = coverage.path.read_bytes().split(b"\n")
        assert coverage.cover(CodeItemKind.SCREEN, "/imports (Proposed)", "S-F1-01") is True
        after = coverage.path.read_bytes().split(b"\n")
        assert len(after) == len(before)
        changed = [(old, new) for old, new in zip(before, after, strict=True) if old != new]
        assert len(changed) == 1
        old, new = changed[0]
        assert old.startswith(b"| screen | /imports (Proposed) |")
        assert old.endswith(b" |  |")
        assert new == old[: -len(b"  |")] + b" S-F1-01 |"
        assert [row.covered_by for row in coverage.rows()] == ["", "S-F1-01", ""]

    def test_a_second_cover_with_the_same_id_returns_false_and_does_not_touch_the_file(self, tmp_path: Path) -> None:
        coverage = self._screens(tmp_path)
        assert coverage.cover(CodeItemKind.SCREEN, "/imports (Proposed)", "S-F1-01") is True
        before = coverage.path.read_bytes()
        mtime = coverage.path.stat().st_mtime_ns
        assert coverage.cover(CodeItemKind.SCREEN, "/imports (Proposed)", "S-F1-01") is False
        assert coverage.path.read_bytes() == before
        assert coverage.path.stat().st_mtime_ns == mtime

    @pytest.mark.parametrize("cell", ["S-F9-09", "UC-F4-01, BR-F4-01", "none, a person said so"])
    def test_a_cell_a_person_filled_is_never_overwritten(self, tmp_path: Path, cell: str) -> None:
        coverage = self._file(tmp_path)
        coverage.write([_screen()], [CodeItemKind.SCREEN])
        text = self._text(coverage).replace("#L3) |  |", f"#L3) | {cell} |", 1)
        coverage.path.write_bytes(text.encode("utf-8"))
        mtime = coverage.path.stat().st_mtime_ns
        assert coverage.cover(CodeItemKind.SCREEN, "/imports (Proposed)", "S-F1-01") is False
        assert coverage.path.read_bytes() == text.encode("utf-8")
        assert coverage.path.stat().st_mtime_ns == mtime

    @pytest.mark.parametrize(
        ("kind", "item"),
        [
            (CodeItemKind.SCREEN, "/unknown (Proposed)"),
            (CodeItemKind.SCREEN, "/imports"),
            (CodeItemKind.ROUTE, "/imports (Proposed)"),
        ],
    )
    def test_cover_without_a_row_of_that_kind_and_item_returns_false_and_changes_nothing(
        self, tmp_path: Path, kind: CodeItemKind, item: str
    ) -> None:
        coverage = self._screens(tmp_path)
        before = coverage.path.read_bytes()
        mtime = coverage.path.stat().st_mtime_ns
        assert coverage.cover(kind, item, "S-F1-01") is False
        assert coverage.path.read_bytes() == before
        assert coverage.path.stat().st_mtime_ns == mtime

    def test_cover_without_a_file_returns_false_and_creates_nothing(self, tmp_path: Path) -> None:
        coverage = self._file(tmp_path)
        assert coverage.cover(CodeItemKind.SCREEN, "/imports (Proposed)", "S-F1-01") is False
        assert not coverage.path.exists()
        assert not coverage.path.parent.exists()

    @pytest.mark.parametrize(
        "content",
        [b"# Coverage \xff\xfe\n", b"# Coverage of F3\n\nno table at all\n"],
    )
    def test_cover_of_an_unreadable_file_raises_unreadable_and_changes_nothing(
        self, tmp_path: Path, content: bytes
    ) -> None:
        coverage = self._file(tmp_path)
        coverage.path.parent.mkdir(parents=True)
        coverage.path.write_bytes(content)
        with pytest.raises(SESpecCoverageUnreadable):
            coverage.cover(CodeItemKind.SCREEN, "/imports (Proposed)", "S-F1-01")
        assert coverage.path.read_bytes() == content
