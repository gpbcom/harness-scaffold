from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.model.module.setup.interview.coverage.coverage import Coverage
from hscaffold.module.setup.interview.catalog.coverage.coverage import CoverageFile
from hscaffold.module.setup.interview.exception import (
    SEInterviewFileInvalid,
    SEInterviewFileMissing,
    SEInterviewFileUnparsable,
)


def a_catalog() -> Catalog:
    return Catalog.model_validate(
        {
            "version": "1",
            "topics": [
                {
                    "id": "FT-01",
                    "part": "functional",
                    "title": "Product and vision",
                    "condition": "always",
                    "becomes": ["vision"],
                    "questions": [{"id": "FT-01.1", "text": "What?", "options": [{"label": "A", "recommended": True}]}],
                },
                {
                    "id": "TT-01",
                    "part": "technical",
                    "group": "conventions",
                    "title": "Conventions",
                    "condition": "always",
                    "becomes": ["rule"],
                    "questions": [{"id": "TT-01.1", "text": "How?", "options": [{"label": "B", "recommended": True}]}],
                },
            ],
        }
    )


def a_row(covered_by: List[str], gap: str = "") -> Dict[str, JsonValue]:
    row: Dict[str, JsonValue] = {
        "topic": "REQ-T01-01 A topic",
        "group": 1,
        "source": "docs/specs/a.md",
        "covered-by": list(covered_by),
    }
    if gap:
        row["gap"] = gap
    return row


def a_coverage(*rows: Dict[str, JsonValue]) -> Coverage:
    return Coverage.model_validate({"checked-against": "2026-12-03", "rows": list(rows)})


class TestCoverageFileCheck:
    def test_a_row_with_an_empty_covered_by_and_no_gap_gives_one_line_starting_with_its_topic(self) -> None:
        lines = CoverageFile().uncovered(a_coverage(a_row([])), a_catalog())

        assert len(lines) == 1
        assert lines[0].startswith("REQ-T01-01 A topic")

    def test_a_row_naming_an_id_the_catalogue_does_not_hold_names_the_topic_and_the_id(self) -> None:
        lines = CoverageFile().uncovered(a_coverage(a_row(["TT-80"])), a_catalog())

        assert len(lines) == 1
        assert lines[0].startswith("REQ-T01-01 A topic")
        assert "TT-80" in lines[0]

    def test_a_gap_row_with_its_reason_gives_no_line(self) -> None:
        coverage = a_coverage(a_row([], gap="Out of a generic tool's scope."))

        assert CoverageFile().uncovered(coverage, a_catalog()) == []

    def test_rows_that_are_all_covered_give_no_line(self) -> None:
        other = a_row(["TT-01", "FT-01"])
        other["topic"] = "REQ-T01-02 Another topic"
        coverage = a_coverage(a_row(["TT-01"]), other)

        assert CoverageFile().uncovered(coverage, a_catalog()) == []

    def test_the_lines_follow_the_order_of_the_rows(self) -> None:
        first = a_row([])
        first["topic"] = "First"
        second = a_row(["TT-80"])
        second["topic"] = "Second"

        lines = CoverageFile().uncovered(a_coverage(first, second), a_catalog())

        assert [line.split(" ")[0] for line in lines] == ["First", "Second"]

    def test_each_unknown_id_of_a_row_gives_its_own_line(self) -> None:
        lines = CoverageFile().uncovered(a_coverage(a_row(["TT-80", "TT-01", "TT-81"])), a_catalog())

        assert len(lines) == 2
        assert "TT-80" in lines[0]
        assert "TT-81" in lines[1]

    def test_load_reads_the_file_of_the_folder(self, tmp_path: Path) -> None:
        document = {"checked-against": "2026-12-03", "rows": [a_row(["TT-01"])]}
        (tmp_path / CoverageFile.COVERAGE_FILE).write_text(yaml.safe_dump(document), encoding="utf-8")

        coverage = CoverageFile(folder=tmp_path).load()

        assert coverage.checked_against == "2026-12-03"
        assert [row.topic for row in coverage.rows] == ["REQ-T01-01 A topic"]
        assert coverage.rows[0].covered_by == ["TT-01"]

    def test_load_of_a_folder_without_the_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEInterviewFileMissing):
            CoverageFile(folder=tmp_path).load()

    def test_load_of_broken_yaml_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / CoverageFile.COVERAGE_FILE).write_text("rows: [unclosed\n", encoding="utf-8")

        with pytest.raises(SEInterviewFileUnparsable):
            CoverageFile(folder=tmp_path).load()

    @pytest.mark.parametrize(
        "document",
        [
            {"rows": []},
            {"checked-against": "2026-12-03", "rows": [a_row([])], "colour": "red"},
            {"checked-against": "2026-12-03", "rows": [{"topic": "x", "group": 9, "source": "s"}]},
        ],
    )
    def test_load_of_an_invalid_document_is_refused(self, tmp_path: Path, document: Dict[str, JsonValue]) -> None:
        (tmp_path / CoverageFile.COVERAGE_FILE).write_text(yaml.safe_dump(document), encoding="utf-8")

        with pytest.raises(SEInterviewFileInvalid):
            CoverageFile(folder=tmp_path).load()
