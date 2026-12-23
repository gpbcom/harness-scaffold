from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.module.spec.usage.usage import UsageCheck
from tests.module.spec.usage.usage.helpers import UsageProject


class TestUnused:
    def unused(self, project: UsageProject) -> List[str]:
        return [document.relative for document in UsageCheck().unused(project.tree())]

    def test_a_persona_cited_by_two_use_cases_passes(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.persona()
        project.use_case("For U01.", number=1)
        project.use_case("For U01 too.", number=2)

        assert self.unused(project) == []

    def test_an_entity_cited_only_by_a_business_rule_passes(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.entity()
        project.use_case()
        project.business_rule("It bounds E-F4-01.")

        assert self.unused(project) == []

    def test_a_persona_cited_only_by_a_business_rule_passes(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.persona()
        project.use_case()
        project.business_rule("It binds U01.")

        assert self.unused(project) == []

    def test_a_persona_nothing_cites_is_unused(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        persona = project.persona()
        project.use_case()

        assert self.unused(project) == [persona]

    def test_an_entity_cited_only_by_another_entity_s_relations_is_unused(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.entity(1, "Invoice", "## Relations\n\nHolds E-F4-02.")
        line = project.entity(2, "Line")
        project.use_case("It writes E-F4-01.")

        assert self.unused(project) == [line]

    @pytest.mark.parametrize("citer", ["screen", "flow", "readme"])
    def test_a_persona_cited_only_outside_use_cases_and_rules_is_unused(self, tmp_path: Path, citer: str) -> None:
        project = UsageProject(tmp_path)
        persona = project.persona()
        project.use_case()
        getattr(project, citer)("Seen by U01.")

        assert self.unused(project) == [persona]

    def test_only_persona_and_entity_pages_are_judged(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.use_case()
        project.business_rule()
        project.screen()
        project.flow()

        assert self.unused(project) == []

    def test_the_unused_pages_are_sorted_by_relative_path(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        order = project.entity(2, "Order")
        seller = project.persona(2, "Seller")
        invoice = project.entity(1, "Invoice")
        buyer = project.persona(1, "Buyer")
        project.use_case()

        assert self.unused(project) == [buyer, seller, invoice, order]
