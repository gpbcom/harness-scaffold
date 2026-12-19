from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.model.module.spec.impact.enums import SpecCitationKind
from hscaffold.module.spec.impact.page.page import PageCitations
from hscaffold.module.spec.impact.search.search import IdSearch
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.spec.check.helpers import CheckProject


class TestPageCitations:
    WHY = "## Why\n\nFilled in.\n"
    GOAL = "## Goal\n\nFilled in.\n"

    def _cited(self, project: CheckProject, spec_ids: List[str]) -> List[SpecCitation]:
        tree = SpecTree(project.docs)
        for path in tree.paths():
            tree.add(path)
        return PageCitations(project.root, IdSearch(spec_ids)).of_tree(tree)

    def _path(self, project: CheckProject, relative: str) -> str:
        return f"{project.FOLDER}/{relative}"

    def test_a_page_that_cites_the_id_in_its_body_is_listed_with_its_path_and_line(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.RULE_TWO, self.WHY, "## Why\n\nSee BR-F4-01 for it.\n")
        line = project.line_of(project.RULE_TWO, "See BR-F4-01")

        found = self._cited(project, ["BR-F4-01"])

        assert found == [
            SpecCitation(
                kind=SpecCitationKind.PAGE, path=self._path(project, project.RULE_TWO), line=line, ids=["BR-F4-01"]
            )
        ]

    def test_two_pages_that_cite_the_id_are_both_listed(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.RULE_TWO, self.WHY, "## Why\n\nSee BR-F4-01.\n")
        project.replace(project.USE_CASE, self.GOAL, "## Goal\n\nSee BR-F4-01.\n")

        found = self._cited(project, ["BR-F4-01"])

        assert sorted(citation.path for citation in found) == sorted(
            [self._path(project, project.RULE_TWO), self._path(project, project.USE_CASE)]
        )
        assert {citation.kind for citation in found} == {SpecCitationKind.PAGE}

    def test_the_untouched_tree_gives_no_citation_of_an_id(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        assert self._cited(project, ["BR-F4-01"]) == []

    def test_a_footer_that_links_to_the_neighbour_with_its_id_is_no_citation(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.RULE_TWO, "⬆️ [Up](README.md)", "⬅️ [BR-F4-01 First rule](br-f4-01-first-rule.md)")

        assert self._cited(project, ["BR-F4-01"]) == []

    def test_the_page_of_one_asked_id_that_cites_another_is_listed_with_that_other_id_only(
        self, tmp_path: Path
    ) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.RULE_TWO, self.WHY, "## Why\n\nSee BR-F4-01.\n")

        found = self._cited(project, ["BR-F4-01", "BR-F4-02"])

        assert [(citation.path, citation.ids) for citation in found] == [
            (self._path(project, project.RULE_TWO), ["BR-F4-01"])
        ]

    def test_a_folder_readme_that_cites_the_id_outside_its_contents_is_listed(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        readme = f"{project.RULES}/README.md"
        project.replace(readme, "**Status:** ✅ specified\n", "**Status:** ✅ specified\n\nSee BR-F4-01.\n")
        line = project.line_of(readme, "See BR-F4-01")

        found = self._cited(project, ["BR-F4-01"])

        assert [(citation.path, citation.line) for citation in found] == [(self._path(project, readme), line)]

    @pytest.mark.parametrize(
        "body",
        [
            "```text\nBR-F4-01\n```\n",
            "Write `BR-F4-01` in code.\n",
            "<!-- BR-F4-01 -->\n",
        ],
        ids=["code-fence", "inline-code", "html-comment"],
    )
    def test_an_id_in_a_code_fence_inline_code_or_an_html_comment_is_not_listed(
        self, tmp_path: Path, body: str
    ) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.RULE_TWO, self.WHY, f"## Why\n\n{body}")

        assert self._cited(project, ["BR-F4-01"]) == []

    def test_two_asked_ids_on_one_line_give_one_citation_that_holds_both(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.replace(project.USE_CASE, self.GOAL, "## Goal\n\nSee BR-F4-02 and BR-F4-01.\n")
        line = project.line_of(project.USE_CASE, "See BR-F4-02")

        found = self._cited(project, ["BR-F4-01", "BR-F4-02"])

        assert found == [
            SpecCitation(
                kind=SpecCitationKind.PAGE,
                path=self._path(project, project.USE_CASE),
                line=line,
                ids=["BR-F4-01", "BR-F4-02"],
            )
        ]
