from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason, DuplicateStatus
from tests.module.spec.duplicate.candidate.candidate.helpers import PairProject


class TestNamePairs:
    @pytest.mark.parametrize(("first_name", "second_name"), [("Customer", "Customers"), ("Customers", "Customer")])
    def test_names_that_differ_by_a_plural_are_one_possible_pair_with_the_smaller_path_first(
        self, tmp_path: Path, first_name: str, second_name: str
    ) -> None:
        project = PairProject(tmp_path)
        second = project.entity(2, second_name)
        first = project.entity(1, first_name)

        pairs = project.candidates()

        assert len(pairs) == 1
        pair = pairs[0]
        assert pair.kind == DuplicateKind.ENTITY
        assert (pair.first, pair.second) == (first, second)
        assert (pair.first_id, pair.second_id) == ("E-F4-01", "E-F4-02")
        assert pair.reasons == [DuplicateReason.NAME]
        assert pair.shared == []
        assert pair.status == DuplicateStatus.POSSIBLE

    def test_two_personas_with_names_that_differ_by_case_and_punctuation_are_a_pair(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        first = project.persona(1, "Team lead")
        second = project.write(f"{PairProject.PERSONAS}/u02-team-leads.md", "# 🧑 U02 TEAM LEADS.\n")

        pairs = project.candidates()

        assert [(pair.kind, pair.first, pair.second, pair.reasons) for pair in pairs] == [
            (DuplicateKind.PERSONA, first, second, [DuplicateReason.NAME])
        ]

    def test_a_persona_and_an_entity_with_one_name_are_never_a_pair(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.persona(1, "Customer")
        project.entity(1, "Customer")

        assert project.candidates() == []

    def test_different_names_are_no_pair(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.entity(1, "Customer")
        project.entity(2, "Client")

        assert project.candidates() == []
