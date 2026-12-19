from __future__ import annotations

from pathlib import Path
from typing import List, Sequence

import pytest

from hscaffold.model.module.spec.change.contradiction.contradiction import SpecChangeContradiction
from hscaffold.module.spec.change.contradiction.search import SpecChangeContradictionSearch
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.spec.check.helpers import CheckProject


class TestSearch:
    CITE = "See BR-F4-01 and BR-F4-02."
    FIRST = CheckProject.RULE_ONE
    SECOND = CheckProject.RULE_TWO

    def _append(self, project: CheckProject, relative: str, lines: Sequence[str]) -> None:
        project.write(relative, project.read(relative) + "\n" + "\n".join(lines) + "\n")

    def _tree(self, project: CheckProject) -> SpecTree:
        tree = SpecTree(project.docs)
        for path in sorted(project.docs.rglob("*.md")):
            tree.add(path)
        return tree

    def _search(
        self,
        project: CheckProject,
        changed: Sequence[str],
    ) -> List[SpecChangeContradiction]:
        search = SpecChangeContradictionSearch()
        return search.search(self._tree(project), [project.path(relative) for relative in changed])

    def _pair(self, tmp_path: Path, first: Sequence[str], second: Sequence[str], cite: bool = True) -> CheckProject:
        project = CheckProject(tmp_path)
        head = [self.CITE] if cite else []
        self._append(project, self.FIRST, [*head, *first])
        self._append(project, self.SECOND, [*head, *second])
        return project

    def test_two_pages_that_give_one_shared_id_two_values_are_one_contradiction(self, tmp_path: Path) -> None:
        project = self._pair(tmp_path, ["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 30 seconds"])
        found = self._search(project, [self.FIRST])
        assert len(found) == 1
        contradiction = found[0]
        assert contradiction.page == self.FIRST
        assert contradiction.other_page == self.SECOND
        assert contradiction.line == project.line_of(self.FIRST, "BR-F4-01 waits")
        assert contradiction.other_line == project.line_of(self.SECOND, "BR-F4-01 waits")

    def test_the_finding_names_the_shared_id_and_both_values(self, tmp_path: Path) -> None:
        project = self._pair(tmp_path, ["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 30 seconds"])
        finding = self._search(project, [self.FIRST])[0].finding
        assert "\n" not in finding
        for text in ("BR-F4-01", "25", "30", "second"):
            assert text in finding

    def test_the_contradiction_offers_four_options(self, tmp_path: Path) -> None:
        project = self._pair(tmp_path, ["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 30 seconds"])
        options = self._search(project, [self.FIRST])[0].options
        assert len(options) == 4
        assert len(set(options)) == 4

    def test_the_first_option_is_the_recommended_one(self, tmp_path: Path) -> None:
        project = self._pair(tmp_path, ["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 30 seconds"])
        assert "recommended" in self._search(project, [self.FIRST])[0].options[0].lower()

    def test_the_contradiction_is_the_same_seen_from_the_other_changed_page(self, tmp_path: Path) -> None:
        project = self._pair(tmp_path, ["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 30 seconds"])
        found = self._search(project, [self.SECOND])
        assert [(item.page, item.other_page) for item in found] == [(self.SECOND, self.FIRST)]

    @pytest.mark.parametrize(
        ("first", "second", "cite"),
        [
            (["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 25 seconds"], True),
            (["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 25 minutes"], True),
            (["BR-F4-01 waits 25 seconds"], ["See BR-F4-01.", "BR-F4-01 waits 30 seconds"], False),
            (["It waits 25 seconds"], ["It waits 30 seconds"], True),
            (["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 25 second"], True),
            (["BR-F4-02 seconds apart, BR-F4-01"], ["BR-F4-01 and BR-F4-02 wait 30 seconds"], True),
            (["BR-F4-01 and BR-F4-02 in [the limits](limits-25%.md)"], ["BR-F4-01 waits 30%"], True),
            (["```", "BR-F4-01 and BR-F4-02 wait 25 seconds", "```"], ["BR-F4-01 waits 30 seconds"], True),
            (["BR-F4-01 waits 25 seconds or 30 seconds"], ["BR-F4-01 waits 30 seconds"], True),
        ],
        ids=[
            "same value",
            "different units",
            "one shared id",
            "no shared id on the lines",
            "plural and singular",
            "number inside an id",
            "link target",
            "code fence",
            "a value in common",
        ],
    )
    def test_cases_that_are_no_contradiction_give_none(
        self, tmp_path: Path, first: List[str], second: List[str], cite: bool
    ) -> None:
        project = self._pair(tmp_path, first, second, cite)
        assert self._search(project, [self.FIRST]) == []

    def test_two_unchanged_pages_that_disagree_give_none(self, tmp_path: Path) -> None:
        project = self._pair(tmp_path, ["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 30 seconds"])
        assert self._search(project, [self.PERSONA_PAGE]) == []

    PERSONA_PAGE = CheckProject.PERSONA

    def test_two_changed_pages_that_disagree_give_one_contradiction(self, tmp_path: Path) -> None:
        project = self._pair(tmp_path, ["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 30 seconds"])
        assert len(self._search(project, [self.FIRST, self.SECOND])) == 1

    def test_the_result_is_sorted_and_the_same_on_a_second_run(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        project.add_pages(2)
        other = f"{CheckProject.RULES}/br-f4-100-generated-rule-100.md"
        third = f"{CheckProject.RULES}/br-f4-101-generated-rule-101.md"
        self._append(project, self.FIRST, [self.CITE, "BR-F4-01 waits 25 seconds"])
        self._append(project, self.SECOND, ["BR-F4-01 waits 30 seconds"])
        self._append(project, other, ["BR-F4-01 waits 40 seconds"])
        self._append(project, third, ["BR-F4-01 waits 50 seconds"])
        first_run = self._search(project, [self.FIRST])
        second_run = self._search(project, [self.FIRST])
        assert len(first_run) == 3
        assert first_run == second_run
        keys = [(item.page, item.line, item.other_page) for item in first_run]
        assert keys == sorted(keys)
        assert [item.other_page for item in first_run] == [self.SECOND, other, third]

    def test_the_search_changes_no_file(self, tmp_path: Path) -> None:
        project = self._pair(tmp_path, ["BR-F4-01 waits 25 seconds"], ["BR-F4-01 waits 30 seconds"])
        before = project.snapshot()
        self._search(project, [self.FIRST])
        assert project.snapshot() == before

    def test_two_shared_ids_are_the_least_that_compares_two_pages(self) -> None:
        assert SpecChangeContradictionSearch.SHARED_IDS_MIN == 2
