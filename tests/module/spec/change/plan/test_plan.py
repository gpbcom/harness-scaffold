from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.spec.change.item.item import SpecChangeItem
from hscaffold.model.module.spec.change.proposal.proposal import SpecChangeProposal
from hscaffold.model.module.spec.change.text.text import SpecChangeText
from hscaffold.module.spec.change.page.page import SpecChangePage
from hscaffold.module.spec.change.plan.plan import SpecChangePlan
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.spec.check.helpers import CheckProject


class TestPlan:
    REASON = "withdrawn, the page keeps its ID"

    def _project(self, tmp_path: Path) -> CheckProject:
        return CheckProject(tmp_path)

    def _tree(self, project: CheckProject) -> SpecTree:
        tree = SpecTree(project.docs)
        for path in tree.paths():
            tree.add(path)
        return tree

    def _plan(self, project: CheckProject) -> SpecChangePlan:
        return SpecChangePlan(project.roots(), project.FOLDER)

    def _body(self, project: CheckProject, relative: str) -> str:
        text = project.read(relative)
        start = text.index("\n# ") + 1
        end = text.rindex("\n---\n")
        return text[start:end].rstrip() + "\n"

    def _new(self, project: CheckProject, spec_id: str, title: str) -> str:
        return self._body(project, project.RULE_TWO).replace("BR-F4-02 Second rule", f"{spec_id} {title}", 1)

    def _item(self, spec_id: str, text: str) -> SpecChangeItem:
        return SpecChangeItem(id=spec_id, text=text)

    def _stub(self, spec_id: str) -> SpecChangeItem:
        return self._item(spec_id, f"# 📏 {spec_id} Stub\n\n**Status:** ✅ specified\n")

    def _digest(self, tree: SpecTree, spec_id: str) -> str:
        return SpecChangePage().digest(tree.holders(spec_id)[0])

    def _proposal(
        self,
        added: Optional[List[SpecChangeItem]] = None,
        modified: Optional[List[SpecChangeItem]] = None,
        removed: Optional[List[str]] = None,
        base: Optional[Dict[str, str]] = None,
    ) -> SpecChangeProposal:
        return SpecChangeProposal.model_validate(
            {
                "ticket": "T3.37",
                "added": added or [],
                "modified": modified or [],
                "removed": removed or [],
                "state": "open",
                "base": base or {},
            }
        )

    def _text(self, texts: List[SpecChangeText], path: Path) -> str:
        found = [item.text for item in texts if item.path == path]
        assert len(found) == 1, f"{path} has {len(found)} texts"
        return found[0]

    def _rules(self, project: CheckProject, name: str) -> Path:
        return project.path(f"{project.RULES}/{name}")

    def _linked(self, project: CheckProject) -> None:
        project.replace(
            project.RULE_ONE,
            "⬆️ [Up](README.md)",
            "⬆️ [Up](README.md) · ➡️ [BR-F4-02 Second rule](br-f4-02-second-rule.md)",
        )
        project.replace(
            project.RULE_TWO, "⬆️ [Up](README.md)", "⬅️ [BR-F4-01 First rule](br-f4-01-first-rule.md) · ⬆️ [Up](README.md)"
        )

    def _valid(self, project: CheckProject) -> SpecChangeProposal:
        tree = self._tree(project)
        base = {"BR-F4-01": self._digest(tree, "BR-F4-01")}
        modified = self._body(project, project.RULE_ONE).replace("Filled in.", "Changed.", 1)
        return self._proposal(
            added=[self._item("BR-F4-03", self._new(project, "BR-F4-03", "Third rule"))],
            modified=[self._item("BR-F4-01", modified)],
            removed=["BR-F4-02"],
            base=base,
        )

    def test_a_valid_proposal_has_no_problem(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        assert self._plan(project).problems(self._valid(project), self._tree(project)) == []

    def test_a_modified_id_that_no_page_holds_is_named(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        proposal = self._proposal(modified=[self._stub("BR-F4-99")])
        assert self._plan(project).problems(proposal, self._tree(project)) == [
            "Modified BR-F4-99: no page holds this ID."
        ]

    def test_a_removed_id_that_no_page_holds_is_named(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        proposal = self._proposal(removed=["BR-F4-99"])
        assert self._plan(project).problems(proposal, self._tree(project)) == [
            "Removed BR-F4-99: no page holds this ID."
        ]

    def test_an_added_id_already_held_is_named(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        proposal = self._proposal(added=[self._stub("BR-F4-02")])
        assert self._plan(project).problems(proposal, self._tree(project)) == [
            "Added BR-F4-02: the ID is already given."
        ]

    def test_an_added_id_recorded_in_ids_but_with_no_page_is_named(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        project.write(f"{project.RULES}/ids.md", "# Given IDs\n\n- BR-F4-77\n")
        proposal = self._proposal(added=[self._stub("BR-F4-77")])
        assert self._plan(project).problems(proposal, self._tree(project)) == [
            "Added BR-F4-77: the ID is already given."
        ]

    def test_an_added_id_above_the_next_free_one_is_accepted(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        proposal = self._proposal(added=[self._stub("BR-F4-50")])
        assert self._plan(project).problems(proposal, self._tree(project)) == []

    def test_an_added_id_whose_owner_has_no_folder_gives_the_reason(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        proposal = self._proposal(added=[self._stub("BR-F9-01")])
        found = self._plan(project).problems(proposal, self._tree(project))
        assert len(found) == 1
        assert found[0].startswith("Added BR-F9-01: ")
        assert "f09" in found[0]
        assert found[0].endswith(".")

    def test_an_added_id_with_an_unknown_prefix_is_named(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        proposal = self._proposal(added=[self._stub("XX-F4-01")])
        assert self._plan(project).problems(proposal, self._tree(project)) == [
            "Added XX-F4-01: no kind has this prefix."
        ]

    def test_the_problems_come_in_the_order_added_modified_removed(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        proposal = self._proposal(
            added=[self._stub("BR-F4-01")], modified=[self._stub("BR-F4-98")], removed=["BR-F4-99"]
        )
        assert self._plan(project).problems(proposal, self._tree(project)) == [
            "Added BR-F4-01: the ID is already given.",
            "Modified BR-F4-98: no page holds this ID.",
            "Removed BR-F4-99: no page holds this ID.",
        ]

    def test_nothing_is_stale_when_the_base_digests_are_those_of_the_pages(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        tree = self._tree(project)
        base = {"BR-F4-01": self._digest(tree, "BR-F4-01"), "BR-F4-02": self._digest(tree, "BR-F4-02")}
        proposal = self._proposal(modified=[self._stub("BR-F4-01")], removed=["BR-F4-02"], base=base)
        assert self._plan(project).stale(proposal, tree) == []

    def test_a_page_whose_body_changed_is_stale_with_its_current_digest(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        base = {"BR-F4-01": self._digest(self._tree(project), "BR-F4-01")}
        project.replace(project.RULE_ONE, "Filled in.", "Edited since.")
        tree = self._tree(project)
        proposal = self._proposal(modified=[self._stub("BR-F4-01")], base=base)
        assert self._plan(project).stale(proposal, tree) == [
            ("BR-F4-01", project.RULE_ONE, self._digest(tree, "BR-F4-01"))
        ]
        assert self._digest(tree, "BR-F4-01") != base["BR-F4-01"]

    def test_a_removed_page_whose_body_changed_is_stale(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        base = {"BR-F4-02": self._digest(self._tree(project), "BR-F4-02")}
        project.replace(project.RULE_TWO, "Filled in.", "Edited since.")
        tree = self._tree(project)
        proposal = self._proposal(removed=["BR-F4-02"], base=base)
        assert self._plan(project).stale(proposal, tree) == [
            ("BR-F4-02", project.RULE_TWO, self._digest(tree, "BR-F4-02"))
        ]

    def test_an_id_with_no_base_row_is_stale(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        tree = self._tree(project)
        proposal = self._proposal(modified=[self._stub("BR-F4-01")])
        assert self._plan(project).stale(proposal, tree) == [
            ("BR-F4-01", project.RULE_ONE, self._digest(tree, "BR-F4-01"))
        ]

    def test_a_page_whose_footer_alone_changed_is_not_stale(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        base = {"BR-F4-01": self._digest(self._tree(project), "BR-F4-01")}
        self._linked(project)
        tree = self._tree(project)
        proposal = self._proposal(modified=[self._stub("BR-F4-01")], base=base)
        assert self._plan(project).stale(proposal, tree) == []

    def test_an_added_page_has_its_breadcrumb_and_footer(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        text = self._new(project, "BR-F4-03", "Third rule")
        proposal = self._proposal(added=[self._item("BR-F4-03", text)])
        texts = self._plan(project).texts(proposal, self._tree(project))
        page = self._text(texts, self._rules(project, "br-f4-03-third-rule.md"))
        breadcrumb = (
            project.read(project.RULE_TWO).splitlines()[0].replace("BR-F4-02 Second rule", "BR-F4-03 Third rule")
        )
        assert page.splitlines()[0] == breadcrumb
        assert text.strip() in page
        assert page.rstrip().endswith("---\n\n⬅️ [BR-F4-02 Second rule](br-f4-02-second-rule.md) · ⬆️ [Up](README.md)")

    def test_the_previous_page_gets_its_next_link(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        text = self._new(project, "BR-F4-03", "Third rule")
        proposal = self._proposal(added=[self._item("BR-F4-03", text)])
        texts = self._plan(project).texts(proposal, self._tree(project))
        assert (
            self._text(texts, project.path(project.RULE_TWO))
            .rstrip()
            .endswith("⬆️ [Up](README.md) · ➡️ [BR-F4-03 Third rule](br-f4-03-third-rule.md)")
        )

    def test_the_readme_gets_a_row_and_ids_the_id(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        text = self._new(project, "BR-F4-03", "Third rule")
        proposal = self._proposal(added=[self._item("BR-F4-03", text)])
        texts = self._plan(project).texts(proposal, self._tree(project))
        rows = [
            line for line in self._text(texts, self._rules(project, "README.md")).splitlines() if "BR-F4-03" in line
        ]
        assert len(rows) == 1
        assert rows[0].startswith("| 📏 | BR-F4-03 | [Third rule](br-f4-03-third-rule.md) |")
        record = self._text(texts, self._rules(project, "ids.md"))
        assert "- BR-F4-03\n" in record
        assert texts[-1].path == self._rules(project, "ids.md")

    def test_two_additions_in_one_folder_are_chained_to_each_other(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        third = self._new(project, "BR-F4-03", "Third rule")
        fourth = self._new(project, "BR-F4-04", "Fourth rule")
        proposal = self._proposal(added=[self._item("BR-F4-03", third), self._item("BR-F4-04", fourth)])
        texts = self._plan(project).texts(proposal, self._tree(project))
        first = self._text(texts, self._rules(project, "br-f4-03-third-rule.md"))
        second = self._text(texts, self._rules(project, "br-f4-04-fourth-rule.md"))
        assert first.rstrip().endswith("· ➡️ [BR-F4-04 Fourth rule](br-f4-04-fourth-rule.md)")
        assert "⬅️ [BR-F4-03 Third rule](br-f4-03-third-rule.md)" in second.rstrip().splitlines()[-1]
        assert "➡️ [BR-F4-03 Third rule](br-f4-03-third-rule.md)" in self._text(texts, project.path(project.RULE_TWO))
        record = self._text(texts, self._rules(project, "ids.md"))
        assert "- BR-F4-03\n" in record
        assert "- BR-F4-04\n" in record

    def test_a_modified_page_equals_the_proposal_text_between_its_breadcrumb_and_footer(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        before = project.read(project.RULE_ONE)
        modified = self._body(project, project.RULE_ONE).replace("Filled in.", "Changed.", 1)
        proposal = self._proposal(modified=[self._item("BR-F4-01", modified)], base={})
        texts = self._plan(project).texts(proposal, self._tree(project))
        assert self._text(texts, project.path(project.RULE_ONE)) == before.replace("Filled in.", "Changed.", 1)

    def test_a_changed_title_relabels_the_contents_row_and_the_neighbours_footers(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._linked(project)
        modified = self._body(project, project.RULE_ONE).replace("First rule", "Renamed rule")
        proposal = self._proposal(modified=[self._item("BR-F4-01", modified)])
        texts = self._plan(project).texts(proposal, self._tree(project))
        readme = self._text(texts, self._rules(project, "README.md"))
        assert "[Renamed rule](br-f4-01-first-rule.md)" in readme
        assert "[First rule]" not in readme
        assert "⬅️ [BR-F4-01 Renamed rule](br-f4-01-first-rule.md)" in self._text(texts, project.path(project.RULE_TWO))
        assert "# 📏 BR-F4-01 Renamed rule" in self._text(texts, project.path(project.RULE_ONE))

    def test_a_removed_page_stays_with_the_status_withdrawn_and_so_does_its_row(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        proposal = self._proposal(removed=["BR-F4-02"])
        texts = self._plan(project).texts(proposal, self._tree(project))
        page = self._text(texts, project.path(project.RULE_TWO))
        assert "**Status:** 🚫" in page
        assert "✅ specified" not in page
        rows = [
            line for line in self._text(texts, self._rules(project, "README.md")).splitlines() if "BR-F4-02" in line
        ]
        assert len(rows) == 1
        assert "🚫" in rows[0]
        assert project.path(project.RULE_TWO).is_file()

    def test_texts_writes_nothing_to_disk(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        before = project.snapshot()
        plan = self._plan(project)
        tree = self._tree(project)
        proposal = self._valid(project)
        plan.problems(proposal, tree)
        plan.stale(proposal, tree)
        texts = plan.texts(proposal, tree)
        plan.changes(proposal, texts, tree)
        assert project.snapshot() == before

    def test_changes_gives_one_change_per_file_of_the_right_kind_and_path(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        plan = self._plan(project)
        tree = self._tree(project)
        proposal = self._valid(project)
        texts = plan.texts(proposal, tree)
        changes = plan.changes(proposal, texts, tree)
        found: Dict[str, Tuple[ChangeKind, Optional[str]]] = {
            change.path: (change.kind, change.reason) for change in changes
        }
        base = f"{project.FOLDER}/{project.RULES}"
        assert len(changes) == len(texts) == len(found) == len({item.path for item in texts})
        assert found[f"{base}/br-f4-03-third-rule.md"][0] == ChangeKind.ADDED
        assert found[f"{base}/ids.md"][0] == ChangeKind.ADDED
        assert found[f"{project.FOLDER}/{project.RULE_ONE}"][0] == ChangeKind.CHANGED
        assert found[f"{base}/README.md"][0] == ChangeKind.CHANGED
        assert found[f"{project.FOLDER}/{project.RULE_TWO}"] == (ChangeKind.REMOVED, self.REASON)

    @pytest.mark.parametrize("relative", ["README.md", "br-f4-01-first-rule.md"])
    def test_every_path_of_the_changes_is_relative_to_the_project_root(self, tmp_path: Path, relative: str) -> None:
        project = self._project(tmp_path)
        plan = self._plan(project)
        tree = self._tree(project)
        proposal = self._valid(project)
        paths = [change.path for change in plan.changes(proposal, plan.texts(proposal, tree), tree)]
        assert f"{project.FOLDER}/{project.RULES}/{relative}" in paths
