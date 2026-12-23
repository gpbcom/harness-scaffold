from __future__ import annotations

from pathlib import Path
from typing import List

from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason
from hscaffold.module.spec.duplicate.candidate.candidate import CandidatePairs
from tests.module.spec.duplicate.candidate.candidate.helpers import PairProject


class TestFieldPairs:
    SHARED = ["total", "buyer", "date", "currency", "status", "number", "address", "tax"]

    def _fields(self, own: str, count: int) -> List[str]:
        return [f"{own}{index}" for index in range(count)]

    def test_the_share_of_fields_that_marks_two_entities_is_80_percent(self) -> None:
        assert CandidatePairs.FIELD_SHARE_MIN == 0.8

    def test_two_entities_that_share_8_of_10_fields_are_a_pair_naming_them_sorted(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.entity(1, "Invoice", self.SHARED + self._fields("left", 2))
        project.entity(2, "Order", list(reversed(self.SHARED)) + self._fields("right", 2))

        pairs = project.candidates()

        assert [(pair.kind, pair.reasons, pair.shared) for pair in pairs] == [
            (DuplicateKind.ENTITY, [DuplicateReason.FIELDS], sorted(self.SHARED))
        ]

    def test_two_entities_that_share_7_of_10_fields_are_no_pair(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.entity(1, "Invoice", self.SHARED[:7] + self._fields("left", 3))
        project.entity(2, "Order", self.SHARED[:7] + self._fields("right", 3))

        assert project.candidates() == []

    def test_the_share_is_counted_against_the_page_with_the_most_fields(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.entity(1, "Invoice", self.SHARED[:4])
        project.entity(2, "Order", self.SHARED[:4] + self._fields("right", 6))

        assert project.candidates() == []

    def test_a_page_with_no_fields_is_never_paired_on_fields(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.entity(1, "Invoice")
        project.entity(2, "Order")
        project.entity(3, "Payment", self.SHARED)

        assert project.candidates() == []

    def test_only_entities_are_compared_on_fields(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        table = "## 🏷️ Fields\n\n| Field | Type |\n| --- | --- |\n| `total` | Text |\n"
        project.persona(1, "Buyer", table)
        project.persona(2, "Seller", table)

        assert project.candidates() == []

    def test_the_reasons_of_a_pair_are_in_a_fixed_order(self, tmp_path: Path) -> None:
        project = PairProject(tmp_path)
        project.glossary([("Invoice", "Invoices")])
        project.entity(1, "Invoice", self.SHARED)
        project.entity(2, "Invoices", self.SHARED)

        pairs = project.candidates()

        assert [pair.reasons for pair in pairs] == [
            [DuplicateReason.NAME, DuplicateReason.ALIAS, DuplicateReason.FIELDS]
        ]
