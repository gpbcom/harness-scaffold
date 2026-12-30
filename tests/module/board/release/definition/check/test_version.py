from __future__ import annotations

from typing import List

import pytest

from hscaffold.model.module.board.release.definition.exception import SEInvalidReleaseDefinitionException
from hscaffold.model.module.board.release.definition.row.row import ReleaseRow
from tests.module.board.release.definition.check.helpers import a_check, a_row, findings_of


class TestReleaseVersionCheck:
    def test_two_releases_in_order_give_no_finding(self) -> None:
        rows = [a_row(line=3, version="1.0.0"), a_row(line=4, version="1.1.0", reached_when="P2")]

        assert findings_of(rows) == []

    def test_an_empty_table_gives_no_finding(self) -> None:
        assert findings_of([]) == []

    def test_a_page_with_no_table_gives_one_finding_on_line_one(self) -> None:
        findings = findings_of(None)

        assert [finding.line for finding in findings] == [1]
        for column in ("Version", "Name", "Reached when", "Artefacts"):
            assert column in findings[0].message

    @pytest.mark.parametrize("version", ["1.0", "v1.0.0", "1.0.0-rc1", "1.0.0.0", "1.x.0", ""])
    def test_a_version_that_is_not_x_y_z_is_named(self, version: str) -> None:
        findings = findings_of([a_row(line=5, version=version)])

        assert [finding.line for finding in findings] == [5]
        assert repr(version) in findings[0].message
        assert "x.y.z" in findings[0].message

    def test_a_version_used_twice_is_named_on_each_of_its_lines(self) -> None:
        rows = [a_row(line=3, version="1.0.0"), a_row(line=4, version="1.0.0", reached_when="P2")]

        findings = findings_of(rows)

        assert [finding.line for finding in findings] == [3, 4]
        for finding in findings:
            assert "1.0.0" in finding.message
            assert "twice" in finding.message
            assert "3, 4" in finding.message

    @pytest.mark.parametrize(
        ("versions", "line", "version", "previous"),
        [
            (["1.1.0", "1.0.0"], 4, "1.0.0", "1.1.0"),
            (["1.10.0", "1.9.0"], 4, "1.9.0", "1.10.0"),
            (["1.1.0", "soon", "1.0.0"], 5, "1.0.0", "1.1.0"),
        ],
    )
    def test_a_version_out_of_order_is_named_with_the_one_before_it(
        self, versions: List[str], line: int, version: str, previous: str
    ) -> None:
        rows = [
            a_row(line=3 + index, version=value, reached_when=f"P{index + 1}") for index, value in enumerate(versions)
        ]

        findings = [finding for finding in findings_of(rows) if "out of order" in finding.message]

        assert [finding.line for finding in findings] == [line]
        assert version in findings[0].message
        assert previous in findings[0].message

    def test_versions_are_ordered_as_numbers(self) -> None:
        rows = [a_row(line=3, version="0.10.0"), a_row(line=4, version="0.11.0", reached_when="P2")]

        assert findings_of(rows, tags=[]) == []

    def test_an_empty_name_is_named(self) -> None:
        findings = findings_of([a_row(line=6, name="")])

        assert [finding.line for finding in findings] == [6]
        assert "1.0.0" in findings[0].message
        assert "name" in findings[0].message

    def test_findings_are_sorted_by_line_then_message(self) -> None:
        rows = [
            a_row(line=7, version="1.0.0", name="", reached_when="P7"),
            a_row(line=2, version="1.1.0", name="", reached_when="P2"),
        ]

        findings = findings_of(rows)

        keys = [(finding.line, finding.message) for finding in findings]
        assert [line for line, _ in keys] == [2, 7, 7]
        assert keys == sorted(keys)

    @pytest.mark.parametrize(
        "row",
        [
            a_row(version="1.0"),
            a_row(name=""),
            a_row(reached_when=""),
            a_row(reached_when="P1, T1.01"),
        ],
        ids=["version", "name", "empty-step", "mixed-step"],
    )
    def test_the_definitions_of_a_refused_row_are_not_built(self, row: ReleaseRow) -> None:
        with pytest.raises(SEInvalidReleaseDefinitionException):
            a_check().definitions([row])
