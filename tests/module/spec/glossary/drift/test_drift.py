from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.glossary.check.check import GlossaryCheck
from hscaffold.module.spec.glossary.drift.drift import DriftCheck
from hscaffold.module.spec.tree.tree import SpecTree


class TestDriftCheck:
    GLOSSARY = (
        "# Glossary\n\n"
        "| Term | Definition | Also called |\n"
        "| --- | --- | --- |\n"
        "| hand-off | The patch a worker gives back. | |\n"
        "| worktree | A separate working copy. | |\n"
        "| Drift | A gap between a page and its source. | |\n"
        "| scope | The reach of a ticket. | extent |\n"
    )

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _tree(self, folder: Path, pages: Dict[str, str], glossary: str = GLOSSARY) -> SpecTree:
        files = dict(pages)
        if glossary:
            files["00-vision/glossary.md"] = glossary
        for name, text in files.items():
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        tree = SpecTree(folder)
        for path in tree.paths():
            tree.add(path)
        return tree

    def _ask(self, tree: SpecTree) -> List[ClarificationFinding]:
        return DriftCheck().questions(tree, self._config())

    def test_it_is_a_semantic_check_named_drift(self) -> None:
        assert issubclass(DriftCheck, SemanticCheck)
        assert DriftCheck.NAME is ClarificationCheck.DRIFT

    @pytest.mark.parametrize(
        ("spelling", "term"),
        [("handoff", "hand-off"), ("work tree", "worktree")],
    )
    def test_another_spelling_of_a_term_gives_one_question(self, tmp_path: Path, spelling: str, term: str) -> None:
        tree = self._tree(tmp_path, {"a.md": f"# A\n\nText.\n\nThe {spelling} is sent.\n"})
        found = self._ask(tree)
        assert len(found) == 1
        assert found[0].check is ClarificationCheck.DRIFT
        assert found[0].page == "a.md"
        assert found[0].line == 5
        assert found[0].finding == f"{spelling!r} is another spelling of the glossary term {term!r}."
        assert [option.label for option in found[0].options] == [
            f"Write it {term!r}",
            f"Record {spelling!r} as an alias of {term!r}",
        ]
        assert all(option.edit is None for option in found[0].options)

    @pytest.mark.parametrize("text", ["The hand off is sent.", "The hand-off is sent.", "The worktree is clean."])
    def test_the_term_and_its_other_forms_pass(self, tmp_path: Path, text: str) -> None:
        tree = self._tree(tmp_path, {"a.md": f"# A\n\n{text}\n"})
        assert self._ask(tree) == []

    def test_a_spelling_of_an_alias_counts_too(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {"a.md": "# A\n\nThe ex tent is wide.\n"})
        found = self._ask(tree)
        assert len(found) == 1
        assert found[0].finding == "'ex tent' is another spelling of the glossary term 'scope'."

    def test_the_alias_itself_passes(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {"a.md": "# A\n\nThe extent is wide.\n"})
        assert self._ask(tree) == []

    def test_one_finding_per_page_and_spelling_at_its_first_line(self, tmp_path: Path) -> None:
        pages = {
            "a.md": "# A\n\nThe handoff is sent.\n\nThe handoff is late.\n",
            "sub/b.md": "# B\n\nText.\n\nA handoff here.\n",
        }
        found = self._ask(self._tree(tmp_path, pages))
        assert sorted((finding.page, finding.line) for finding in found) == [("a.md", 3), ("sub/b.md", 5)]

    @pytest.mark.parametrize("line", ["**Drift:** a gap.", "- **Drift**: a gap."])
    def test_a_page_that_defines_a_term_again_gives_one_question(self, tmp_path: Path, line: str) -> None:
        tree = self._tree(tmp_path, {"a.md": f"# A\n\n{line}\n"})
        found = self._ask(tree)
        assert len(found) == 1
        assert found[0].page == "a.md"
        assert found[0].line == 3
        assert found[0].finding == "The page defines 'Drift' again, in a sense the glossary may not give it."
        assert [option.label for option in found[0].options] == [
            "Use the glossary's sense of 'Drift'",
            "Give this sense a term of its own in the glossary",
        ]

    def test_the_glossary_page_itself_gives_none(self, tmp_path: Path) -> None:
        glossary = self.GLOSSARY + "\n**Drift:** a gap.\n\nThe handoff is sent.\n"
        assert self._ask(self._tree(tmp_path, {}, glossary)) == []

    def test_a_defined_word_that_is_no_term_gives_nothing(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {"a.md": "# A\n\n**Note:** a remark.\n"})
        assert self._ask(tree) == []

    def test_text_in_code_gives_nothing(self, tmp_path: Path) -> None:
        text = "# A\n\n```\nThe handoff is sent.\n**Drift:** a gap.\n```\n\nUse `handoff` here.\n"
        assert self._ask(self._tree(tmp_path, {"a.md": text})) == []

    def test_no_glossary_page_gives_nothing_and_no_notice(self, tmp_path: Path) -> None:
        check = DriftCheck()
        tree = self._tree(tmp_path, {"a.md": "# A\n\nThe handoff is sent.\n"}, glossary="")
        assert check.questions(tree, self._config()) == []
        assert check.notices == []

    def test_an_unreadable_glossary_gives_a_notice_and_no_question(self, tmp_path: Path) -> None:
        check = DriftCheck()
        tree = self._tree(tmp_path, {"a.md": "# A\n\nThe handoff is sent.\n"}, glossary="# Glossary\n\nNo table.\n")
        assert check.questions(tree, self._config()) == []
        assert check.notices == [GlossaryCheck.UNREADABLE.format(page="00-vision/glossary.md")]

    def test_a_glossary_page_given_by_name_is_read(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {"terms.md": self.GLOSSARY, "a.md": "# A\n\nThe handoff is sent.\n"}, glossary="")
        found = DriftCheck("terms.md").questions(tree, self._config())
        assert [finding.page for finding in found] == ["a.md"]

    def test_notices_are_emptied_between_runs(self, tmp_path: Path) -> None:
        check = DriftCheck()
        broken = self._tree(tmp_path / "one", {}, glossary="# Glossary\n\nNo table.\n")
        check.questions(broken, self._config())
        assert len(check.notices) == 1
        good = self._tree(tmp_path / "two", {"a.md": "# A\n\nText.\n"})
        assert check.questions(good, self._config()) == []
        assert check.notices == []

    def test_no_file_changes(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {"a.md": "# A\n\nThe handoff is sent.\n\n**Drift:** a gap.\n"})
        before = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}
        assert self._ask(tree)
        after = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}
        assert after == before
