from __future__ import annotations

from typing import List

import pytest

from hscaffold.model.module.board.release.definition.enums import ReleaseStepKind
from tests.module.board.release.definition.check.helpers import a_check, a_row, findings_of


class TestReleaseStepCheck:
    def test_an_unknown_phase_is_named_with_its_row(self) -> None:
        findings = findings_of([a_row(line=4, reached_when="P7")])

        assert [finding.line for finding in findings] == [4]
        assert "1.0.0" in findings[0].message
        assert "P7" in findings[0].message
        assert "Closest" not in findings[0].message

    def test_an_unknown_id_is_named_with_the_closest_ids(self) -> None:
        findings = findings_of([a_row(line=4, reached_when="T1.09")])

        assert [finding.line for finding in findings] == [4]
        assert "T1.09" in findings[0].message
        assert "Closest:" in findings[0].message
        for closest in ("T1.01", "T1.02", "T1.03"):
            assert closest in findings[0].message

    def test_each_unknown_id_is_named(self) -> None:
        findings = findings_of([a_row(reached_when="T9.01, T9.02")])

        assert len(findings) == 2
        assert "T9.01" in findings[0].message
        assert "T9.02" in findings[1].message

    def test_a_part_that_is_no_id_is_only_unknown(self) -> None:
        findings = findings_of([a_row(reached_when="soon")])

        assert len(findings) == 1
        assert "soon" in findings[0].message
        assert "mixes" not in findings[0].message

    def test_an_empty_step_is_named(self) -> None:
        findings = findings_of([a_row(line=5, reached_when="")])

        assert [finding.line for finding in findings] == [5]
        assert "step" in findings[0].message
        assert "empty" in findings[0].message

    @pytest.mark.parametrize(
        "step",
        ["P1, T1.01", "E1.1, T1.01", "P1, P2", "E1.1, E1.2", "T1.01, T1.01"],
    )
    def test_a_step_that_mixes_kinds_is_named_with_the_step(self, step: str) -> None:
        findings = findings_of([a_row(line=6, reached_when=step)])

        assert [finding.line for finding in findings] == [6]
        assert "mixes" in findings[0].message
        assert step in findings[0].message

    @pytest.mark.parametrize(
        ("first", "second"),
        [("P1", "P1"), ("E1.1", "E1.1"), ("P1", "[P1](phases/p1.md)"), ("T1.01, T1.02", "T1.02, T1.01")],
    )
    def test_two_rows_on_one_step_are_both_named(self, first: str, second: str) -> None:
        rows = [
            a_row(line=3, version="1.0.0", reached_when=first),
            a_row(line=4, version="1.1.0", reached_when=second),
        ]

        findings = findings_of(rows)

        assert [finding.line for finding in findings] == [3, 4]
        assert "1.1.0" in findings[0].message
        assert "1.0.0" in findings[1].message

    def test_a_phase_and_one_of_its_epics_are_different_steps(self) -> None:
        rows = [a_row(line=3, reached_when="P1"), a_row(line=4, version="1.1.0", reached_when="E1.1")]

        assert findings_of(rows) == []

    @pytest.mark.parametrize(
        ("reached_when", "kind", "step"),
        [
            ("[P1](phases/p1.md)", ReleaseStepKind.PHASE, ["P1"]),
            ("E2.1", ReleaseStepKind.EPIC, ["E2.1"]),
            ("T1.01, T2.02", ReleaseStepKind.TICKETS, ["T1.01", "T2.02"]),
        ],
    )
    def test_a_valid_row_is_built_with_its_step(
        self, reached_when: str, kind: ReleaseStepKind, step: List[str]
    ) -> None:
        definitions = a_check().definitions([a_row(line=8, reached_when=reached_when)])

        assert len(definitions) == 1
        assert definitions[0].step_kind == kind
        assert definitions[0].step == step
        assert definitions[0].line == 8

    def test_the_definitions_keep_the_order_of_the_page(self) -> None:
        rows = [a_row(line=3, version="1.0.0"), a_row(line=4, version="1.1.0", name="Second", reached_when="P2")]

        definitions = a_check().definitions(rows)

        assert [(definition.version, definition.name) for definition in definitions] == [
            ("1.0.0", "First public release"),
            ("1.1.0", "Second"),
        ]
