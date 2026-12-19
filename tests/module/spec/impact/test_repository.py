from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.spec.impact.impact import SpecImpact
from hscaffold.module.spec.impact.page.page import PageCitations
from hscaffold.module.spec.impact.search.search import IdSearch


class TestRepository:
    PROJECT = Path(__file__).resolve().parents[4]
    CITING = "docs/specs/02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md"
    OWN = "docs/specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md"

    def test_the_use_case_of_this_command_cites_br_f4_02_and_the_page_of_that_rule_does_not_cite_itself(
        self, tmp_path: Path
    ) -> None:
        flow = SpecImpact(ScopeRoots(project=self.PROJECT, home=tmp_path))
        tree = flow.read()

        found = PageCitations(self.PROJECT, IdSearch(["BR-F4-02"])).of_tree(tree)

        paths = {citation.path for citation in found}
        assert self.CITING in paths
        assert self.OWN not in paths
