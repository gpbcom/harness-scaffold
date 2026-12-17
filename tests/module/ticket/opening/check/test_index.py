from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.module.ticket.opening.check.index import SpecItemIndex


class TestIndex:
    def _page(self, specs: Path, name: str, text: str = "# Page\n") -> Path:
        path = specs / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _specs(self, tmp_path: Path) -> Path:
        specs = tmp_path / "specs"
        self._page(specs, "02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket.md")
        self._page(specs, "02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket.md")
        self._page(specs, "02-functional/f05-tickets/business-rules/br-f5-06-states-nothing.md")
        self._page(specs, "06-decisions/d33-sprints.md")
        self._page(specs, "05-non-functional/accessibility.md", "1. **NFR-ACC-01.** Not by colour alone.\n")
        self._page(specs, "_templates/uc-f5-09-template.md")
        return specs

    def test_an_id_is_cited_once_in_order_of_first_citation(self, tmp_path: Path) -> None:
        index = SpecItemIndex(tmp_path)
        text = "See BR-F5-06, then UC-F5-01 and BR-F5-06 again, then D33."
        assert index.cited(text) == ["BR-F5-06", "UC-F5-01", "D33"]

    @pytest.mark.parametrize(
        "item",
        ["UC-F5-01", "FL-F5-02", "BR-F5-03", "E-F5-01", "S-F5-04", "REQ-T01-06", "I-F5-01", "NFR-ACC-01", "D33", "Q12"],
    )
    def test_every_shape_of_id_is_found(self, tmp_path: Path, item: str) -> None:
        assert SpecItemIndex(tmp_path).cited(f"It cites {item}.") == [item]

    def test_a_range_gives_each_of_its_ids(self, tmp_path: Path) -> None:
        index = SpecItemIndex(tmp_path)
        assert index.cited("UC-F5-01 to UC-F5-03") == ["UC-F5-01", "UC-F5-02", "UC-F5-03"]

    @pytest.mark.parametrize("text", ["T5.06", "S15", "E5.2", "Sprint S15 of epic E5.2 for T5.06"])
    def test_a_ticket_a_sprint_and_an_epic_are_no_items(self, tmp_path: Path, text: str) -> None:
        assert SpecItemIndex(tmp_path).cited(text) == []

    def test_an_id_inside_a_longer_word_is_not_found(self, tmp_path: Path) -> None:
        assert SpecItemIndex(tmp_path).cited("XUC-F5-01 and D33x") == []

    def test_an_id_resolves_to_the_page_whose_name_starts_with_it(self, tmp_path: Path) -> None:
        specs = self._specs(tmp_path)
        page = SpecItemIndex(specs).page("UC-F5-01")
        assert page == specs / "02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket.md"

    def test_a_decision_resolves_to_its_page(self, tmp_path: Path) -> None:
        specs = self._specs(tmp_path)
        assert SpecItemIndex(specs).page("D33") == specs / "06-decisions/d33-sprints.md"

    def test_a_non_functional_id_resolves_to_the_page_that_holds_it(self, tmp_path: Path) -> None:
        specs = self._specs(tmp_path)
        assert SpecItemIndex(specs).page("NFR-ACC-01") == specs / "05-non-functional/accessibility.md"

    def test_an_unheld_non_functional_id_has_no_page(self, tmp_path: Path) -> None:
        assert SpecItemIndex(self._specs(tmp_path)).page("NFR-ACC-99") is None

    def test_a_page_of_the_templates_is_left_out(self, tmp_path: Path) -> None:
        assert SpecItemIndex(self._specs(tmp_path)).page("UC-F5-09") is None

    def test_an_id_with_no_page_has_none(self, tmp_path: Path) -> None:
        assert SpecItemIndex(self._specs(tmp_path)).page("UC-F9-99") is None

    def test_the_ids_with_no_page_are_missing_in_order(self, tmp_path: Path) -> None:
        index = SpecItemIndex(self._specs(tmp_path))
        items: List[str] = ["UC-F9-99", "UC-F5-01", "D999", "BR-F5-06", "UC-F8-01"]
        assert index.missing(items) == ["UC-F9-99", "D999", "UC-F8-01"]

    def test_an_absent_specifications_folder_leaves_every_id_missing(self, tmp_path: Path) -> None:
        index = SpecItemIndex(tmp_path / "absent")
        assert index.page("UC-F5-01") is None
        assert index.missing(["UC-F5-01"]) == ["UC-F5-01"]
