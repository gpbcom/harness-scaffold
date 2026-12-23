from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason
from tests.module.spec.duplicate.candidate.candidate.helpers import PairProject


class TestUseCasePairs:
    def test_two_personas_cited_by_exactly_the_same_use_cases_are_a_pair(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        first = project.persona(1, "Buyer")
        second = project.persona(2, "Seller")
        project.use_case(2, ["U01", "U02"])
        project.use_case(1, ["U02", "U01"])

        pairs = project.candidates()

        assert len(pairs) == 1
        assert pairs[0].kind == DuplicateKind.PERSONA
        assert (pairs[0].first, pairs[0].second) == (first, second)
        assert (pairs[0].first_id, pairs[0].second_id) == ("U01", "U02")
        assert pairs[0].reasons == [DuplicateReason.USE_CASES]
        assert pairs[0].shared == ["UC-F4-01", "UC-F4-02"]

    @pytest.mark.parametrize(
        ("first_case", "second_case"),
        [(["U01", "U02"], ["U01"]), (["U01"], ["U02"]), ([], [])],
    )
    def test_personas_with_different_use_cases_or_none_are_no_pair(
        self, tmp_path: Path, first_case: List[str], second_case: List[str]
    ) -> None:
        project = PairProject(tmp_path)
        project.persona(1, "Buyer")
        project.persona(2, "Seller")
        project.use_case(1, first_case)
        project.use_case(2, second_case)

        assert project.candidates() == []

    def test_a_citation_from_a_business_rule_is_no_use_case(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.persona(1, "Buyer")
        project.persona(2, "Seller")
        project.rule(1, ["U01", "U02"])

        assert project.candidates() == []

    def test_only_personas_are_compared_on_use_cases(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.entity(1, "Invoice")
        project.entity(2, "Order")
        project.use_case(1, ["E-F4-01", "E-F4-02"])

        assert project.candidates() == []

    def test_the_personas_come_before_the_entities_each_sorted_by_their_pages(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        buyer = project.persona(1, "Buyer")
        seller = project.persona(2, "Seller")
        owner = project.persona(3, "Owner")
        invoice = project.entity(1, "Invoice")
        invoices = project.entity(2, "Invoices")
        order = project.entity(3, "Order")
        orders = project.entity(4, "Orders")
        project.use_case(1, ["U01", "U02", "U03"])
        finder = project.finder()

        pairs = finder.candidates(list(reversed(finder.tree.pages())))

        assert [(pair.first, pair.second) for pair in pairs] == [
            (buyer, seller),
            (buyer, owner),
            (seller, owner),
            (invoice, invoices),
            (order, orders),
        ]
