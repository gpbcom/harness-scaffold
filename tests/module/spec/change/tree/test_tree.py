from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.module.spec.change.item.item import SpecChangeItem
from hscaffold.model.module.spec.change.proposal.proposal import SpecChangeProposal
from hscaffold.module.spec.change.plan.plan import SpecChangePlan
from hscaffold.module.spec.change.tree.tree import SpecChangeTree
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.spec.check.helpers import CheckProject


class TestTree:
    def _body(self, project: CheckProject, relative: str) -> str:
        text = project.read(relative)
        start = text.index("\n# ") + 1
        end = text.rindex("\n---\n")
        return text[start:end].rstrip() + "\n"

    def _disk(self, project: CheckProject) -> SpecTree:
        tree = SpecTree(project.docs)
        for path in tree.paths():
            tree.add(path)
        return tree

    def _proposal(self, project: CheckProject, text: str, modified: bool = False) -> SpecChangeProposal:
        item = SpecChangeItem(id="BR-F4-01" if modified else "BR-F4-03", text=text)
        return SpecChangeProposal.model_validate(
            {
                "ticket": "T3.37",
                "added": [] if modified else [item],
                "modified": [item] if modified else [],
                "removed": [],
                "state": "open",
                "base": {},
            }
        )

    def _added(self, project: CheckProject) -> str:
        return self._body(project, project.RULE_TWO).replace("BR-F4-02 Second rule", "BR-F4-03 Third rule", 1)

    def _merged(self, project: CheckProject, proposal: SpecChangeProposal) -> SpecChangeTree:
        texts = SpecChangePlan(project.roots(), project.FOLDER).texts(proposal, self._disk(project))
        tree = SpecChangeTree(project.docs, {item.path: item.text for item in texts})
        for path in tree.paths():
            tree.add(path)
        return tree

    def test_the_tree_lists_an_added_page_that_is_not_on_disk(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        added = project.path(f"{project.RULES}/br-f4-03-third-rule.md")
        tree = SpecChangeTree(project.docs, {added: "# 📏 BR-F4-03 Third rule\n"})
        found = tree.paths()
        assert added in found
        assert not added.exists()
        assert found == sorted(found, key=lambda path: path.relative_to(project.docs).as_posix())
        assert set(SpecTree(project.docs).paths()) < set(found)

    def test_the_tree_leaves_out_the_texts_the_base_tree_leaves_out(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        left_out = [
            project.path(f"{project.RULES}/ids.md"),
            project.path("_templates/page.md"),
            project.path(".hidden/page.md"),
            project.path(f"{project.RULES}/notes.txt"),
        ]
        texts: Dict[Path, str] = {path: "# Left out\n" for path in left_out}
        assert SpecChangeTree(project.docs, texts).paths() == SpecTree(project.docs).paths()

    def test_the_tree_reads_the_given_text_of_an_added_page(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        added = project.path(f"{project.RULES}/br-f4-03-third-rule.md")
        tree = SpecChangeTree(project.docs, {added: "# 📏 BR-F4-03 Third rule\n\nGiven.\n"})
        document = tree.add(added)
        assert document.text == "# 📏 BR-F4-03 Third rule\n\nGiven.\n"
        assert tree.holders("BR-F4-03") == [document]
        assert tree.document(added) is document

    def test_the_tree_reads_the_given_text_of_a_changed_page_and_the_disk_for_the_others(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        changed = project.path(project.RULE_ONE)
        tree = SpecChangeTree(project.docs, {changed: "# 📏 BR-F4-01 First rule\n\nGiven.\n"})
        assert tree.add(changed).text == "# 📏 BR-F4-01 First rule\n\nGiven.\n"
        assert tree.add(project.path(project.RULE_TWO)).text == project.read(project.RULE_TWO)
        assert project.read(project.RULE_ONE) != "# 📏 BR-F4-01 First rule\n\nGiven.\n"

    def test_the_findings_of_the_tree_of_a_valid_proposal_are_none(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        tree = self._merged(project, self._proposal(project, self._added(project)))
        config = HarnessConfigFile().load(project.root / "harness.yaml")
        assert any(document.relative.endswith("br-f4-03-third-rule.md") for document in tree.pages())
        assert project.flow().findings(tree, config) == []

    def test_the_findings_of_the_tree_of_a_valid_change_of_a_page_are_none(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        text = self._body(project, project.RULE_ONE).replace("Filled in.", "Changed.", 1)
        tree = self._merged(project, self._proposal(project, text, modified=True))
        config = HarnessConfigFile().load(project.root / "harness.yaml")
        assert project.flow().findings(tree, config) == []

    def test_the_findings_of_the_tree_name_the_breach_of_a_page_that_lacks_a_section(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        text = self._added(project).replace("## Why\n\nFilled in.\n\n", "", 1)
        assert "## Why" not in text
        tree = self._merged(project, self._proposal(project, text))
        config = HarnessConfigFile().load(project.root / "harness.yaml")
        found: List[str] = [
            f"{finding.page} {finding.check} {finding.message}" for finding in project.flow().findings(tree, config)
        ]
        assert len(found) == 1
        assert found[0].startswith(f'{project.RULES}/br-f4-03-third-rule.md sections "## Why" is missing.')
