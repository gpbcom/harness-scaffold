from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.board.release.definition.enums import ReleaseStepKind
from hscaffold.module.board.release.definition.step.step import ReleaseSteps
from tests.module.board.release.definition.check.helpers import ROADMAP, sample_records


class TestReleaseSteps:
    def test_the_known_ids_are_those_of_the_records_in_order(self) -> None:
        assert ReleaseSteps(sample_records()).known() == [roadmap_id for roadmap_id, _ in ROADMAP]

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("P1", ["P1"]),
            ("[P1](phases/p1.md)", ["P1"]),
            ("T2.02, T2.01", ["T2.02", "T2.01"]),
            ("[T1.01](p1.md#s1), T1.02", ["T1.01", "T1.02"]),
            (" ,T1.01,, ", ["T1.01"]),
            ("", []),
        ],
    )
    def test_a_cell_is_split_into_its_ids(self, text: str, expected: List[str]) -> None:
        assert ReleaseSteps(sample_records()).parse(text) == expected

    @pytest.mark.parametrize(
        ("ids", "expected"),
        [
            (["P1"], ReleaseStepKind.PHASE),
            (["E1.1"], ReleaseStepKind.EPIC),
            (["T1.01"], ReleaseStepKind.TICKETS),
            (["T1.01", "T2.01"], ReleaseStepKind.TICKETS),
            (["P1", "T1.01"], None),
            (["P1", "P2"], None),
            (["E1.1", "E1.2"], None),
            (["T1.01", "T1.01"], None),
            (["soon"], None),
            ([], None),
        ],
    )
    def test_the_kind_of_a_step(self, ids: List[str], expected: Optional[ReleaseStepKind]) -> None:
        assert ReleaseSteps(sample_records()).kind(ids) == expected

    def test_the_unknown_ids_are_returned_in_order(self) -> None:
        assert ReleaseSteps(sample_records()).unknown(["P7", "P1", "T9.01"]) == ["P7", "T9.01"]

    @pytest.mark.parametrize(
        ("roadmap_id", "expected"),
        [("T1.09", ["T1.01", "T1.02", "T1.03"]), ("P7", [])],
    )
    def test_the_closest_ids_of_an_unknown_one(self, roadmap_id: str, expected: List[str]) -> None:
        assert sorted(ReleaseSteps(sample_records()).closest(roadmap_id)) == expected

    @pytest.mark.parametrize(
        ("kind", "ids", "expected"),
        [
            (ReleaseStepKind.PHASE, ["P1"], ["T1.01", "T1.02", "T1.03"]),
            (ReleaseStepKind.PHASE, ["P3"], ["T3.01"]),
            (ReleaseStepKind.EPIC, ["E1.1"], ["T1.01", "T1.02"]),
            (ReleaseStepKind.TICKETS, ["T1.03", "T2.01"], ["T1.03", "T2.01"]),
        ],
    )
    def test_the_tickets_of_a_step(self, kind: ReleaseStepKind, ids: List[str], expected: List[str]) -> None:
        assert ReleaseSteps(sample_records()).tickets(kind, ids) == expected
