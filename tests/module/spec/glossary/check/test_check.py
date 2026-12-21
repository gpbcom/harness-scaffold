from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import pytest

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.module.spec.glossary.check.check import GlossaryCheck
from hscaffold.module.spec.tree.tree import SpecTree


class TestGlossaryCheck:
    GLOSSARY_PAGE = "00-vision/glossary.md"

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

    def _glossary(self, rows: List[str], extra: str = "") -> str:
        lines = ["# Glossary", "", "| Term | Definition | Also called |", "| --- | --- | --- |"]
        lines.extend(rows)
        lines.extend(["", "## Exceptions", "", "- ordinary", ""])
        return "\n".join(lines) + extra

    def _rows(self) -> List[str]:
        return [
            "| installation scope | Where it is installed. | |",
            "| hand-off | Giving work over. | handover |",
        ]

    def _tree(self, root: Path, pages: Dict[str, str], glossary: Optional[str] = "") -> SpecTree:
        if glossary == "":
            glossary = self._glossary(self._rows())
        if glossary is not None:
            pages = {**pages, self.GLOSSARY_PAGE: glossary}
        for name, text in pages.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return SpecTree(root)

    def _ask(self, root: Path, pages: Dict[str, str], glossary: Optional[str] = "") -> List[ClarificationFinding]:
        return GlossaryCheck().questions(self._tree(root, pages, glossary), self._config())

    def _labels(self, finding: ClarificationFinding) -> List[str]:
        return [option.label for option in finding.options]

    def test_a_bold_term_close_to_a_glossary_term_recommends_that_term(self, tmp_path: Path) -> None:
        found = self._ask(tmp_path, {"01-a/a.md": "# A\n\nText.\n\n**installation scop** is here.\n"})
        assert len(found) == 1
        assert found[0].check is ClarificationCheck.GLOSSARY
        assert found[0].page == "01-a/a.md"
        assert found[0].line == 5
        assert found[0].finding == "'installation scop' is not in the glossary."
        assert self._labels(found[0]) == [
            "Use the glossary term 'installation scope'",
            "Add 'installation scop' to the glossary",
        ]

    def test_a_bold_term_far_from_every_term_recommends_adding_it(self, tmp_path: Path) -> None:
        found = self._ask(tmp_path, {"01-a/a.md": "# A\n\n**zebra crossing** is here.\n"})
        assert len(found) == 1
        assert found[0].finding == "'zebra crossing' is not in the glossary."
        assert self._labels(found[0]) == [
            "Add 'zebra crossing' to the glossary",
            "Keep 'zebra crossing', it is ordinary English",
        ]
        assert found[0].recommended == 1

    def test_a_second_word_names_both_pages_and_puts_the_glossary_word_first(self, tmp_path: Path) -> None:
        found = self._ask(
            tmp_path,
            {
                "01-a/b.md": "# B\n\nWe install scope here.\n",
                "02-a/c.md": "# C\n\nThe installation scope is set.\n",
            },
        )
        assert len(found) == 1
        assert found[0].page == "01-a/b.md"
        assert found[0].line == 3
        assert found[0].finding == (
            "'install scope' looks like a second word for the glossary term 'installation scope', used on 02-a/c.md."
        )
        assert self._labels(found[0]) == [
            "Use the glossary term 'installation scope'",
            "Record 'install scope' as an alias of 'installation scope'",
            "Keep 'install scope' as a new term",
        ]

    def test_a_second_word_used_nowhere_else_points_to_the_glossary_page(self, tmp_path: Path) -> None:
        found = self._ask(tmp_path, {"01-a/b.md": "# B\n\nWe install scope here.\n"})
        assert len(found) == 1
        assert found[0].finding.endswith(f"used on {self.GLOSSARY_PAGE}.")

    def test_an_alias_passes_with_one_hint_in_the_notices(self, tmp_path: Path) -> None:
        check = GlossaryCheck()
        tree = self._tree(tmp_path, {"01-a/a.md": "# A\n\nThe handover is done.\n"})
        assert check.questions(tree, self._config()) == []
        assert check.notices == ["Hint: 01-a/a.md line 3 says 'handover', the glossary's main word is 'hand-off'."]

    def test_no_glossary_page_gives_exactly_one_finding(self, tmp_path: Path) -> None:
        found = self._ask(tmp_path, {"01-a/a.md": "# A\n\n**zebra crossing** is here.\n"}, glossary=None)
        assert len(found) == 1
        assert found[0].page == self.GLOSSARY_PAGE
        assert found[0].line == 1
        assert found[0].finding == f"The specifications have no glossary page {self.GLOSSARY_PAGE}."
        assert self._labels(found[0]) == [
            f"Create the glossary page {self.GLOSSARY_PAGE}",
            "Go on without a glossary",
        ]

    def test_an_unreadable_glossary_gives_no_question_and_one_notice(self, tmp_path: Path) -> None:
        check = GlossaryCheck()
        tree = self._tree(tmp_path, {"01-a/a.md": "# A\n\n**zebra crossing**\n"}, glossary="# Glossary\n\nNo table.\n")
        assert check.questions(tree, self._config()) == []
        assert check.notices == [GlossaryCheck.UNREADABLE.format(page=self.GLOSSARY_PAGE)]

    def test_a_duplicate_term_gives_a_question_on_the_glossary_page(self, tmp_path: Path) -> None:
        glossary = self._glossary(["| alpha | x | |", "| beta | y | |", "| alpha | z | |"])
        found = self._ask(tmp_path, {}, glossary)
        assert len(found) == 1
        assert found[0].page == self.GLOSSARY_PAGE
        assert found[0].line == 7
        assert found[0].finding == "The glossary defines 'alpha' twice, also on line 5."
        assert self._labels(found[0]) == ["Keep one row of 'alpha'", "Keep both rows"]

    def test_an_alias_that_is_also_a_term_gives_a_question_on_the_glossary_page(self, tmp_path: Path) -> None:
        glossary = self._glossary(["| alpha | x | beta |", "| beta | y | |"])
        found = self._ask(tmp_path, {}, glossary)
        assert len(found) == 1
        assert found[0].page == self.GLOSSARY_PAGE
        assert found[0].line == 5
        assert found[0].finding == "The glossary gives 'beta' as an alias of 'alpha' and as a term of its own."
        assert self._labels(found[0]) == ["Keep 'beta' as a term only", "Keep 'beta' as an alias of 'alpha' only"]

    @pytest.mark.parametrize(
        "body",
        [
            "# A\n\n**ordinary** word.\n",
            "# A\n\n**Note:** text.\n",
            "# A\n\n**Done.** text.\n",
            "# A\n\n```\n**zebra crossing**\n```\n",
            "# A\n\nSee `**zebra crossing**` here.\n",
            "# A\n\n**hand-off** is the term.\n",
        ],
        ids=["exception", "colon", "full-stop", "code-fence", "inline-code", "exact-term"],
    )
    def test_texts_that_are_no_candidate_give_nothing(self, tmp_path: Path, body: str) -> None:
        assert self._ask(tmp_path, {"01-a/a.md": body}) == []

    def test_the_glossary_page_itself_is_not_checked(self, tmp_path: Path) -> None:
        glossary = self._glossary(self._rows(), extra="\n**zebra crossing** and install scope.\n")
        assert self._ask(tmp_path, {}, glossary) == []

    def test_one_finding_is_given_per_word_at_its_first_line(self, tmp_path: Path) -> None:
        body = "# A\n\n**zebra crossing** here.\n\nAgain **zebra crossing**.\n\n**giraffe** too.\n"
        found = self._ask(tmp_path, {"01-a/a.md": body})
        assert [(item.line, item.finding) for item in found] == [
            (3, "'zebra crossing' is not in the glossary."),
            (7, "'giraffe' is not in the glossary."),
        ]

    def test_one_finding_is_given_per_page(self, tmp_path: Path) -> None:
        body = "# A\n\n**zebra crossing** here.\n"
        found = self._ask(tmp_path, {"01-a/a.md": body, "01-a/b.md": body})
        assert [item.page for item in found] == ["01-a/a.md", "01-a/b.md"]

    def test_the_notices_are_emptied_between_two_runs(self, tmp_path: Path) -> None:
        check = GlossaryCheck()
        first = self._tree(tmp_path / "first", {"01-a/a.md": "# A\n\n**x**\n"}, glossary="# Glossary\n")
        check.questions(first, self._config())
        assert len(check.notices) == 1
        second = self._tree(tmp_path / "second", {"01-a/a.md": "# A\n\nPlain text.\n"})
        assert check.questions(second, self._config()) == []
        assert check.notices == []

    def test_no_file_of_the_tree_changes(self, tmp_path: Path) -> None:
        tree = self._tree(tmp_path, {"01-a/a.md": "# A\n\n**zebra crossing** and the handover.\n"})
        before = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}
        GlossaryCheck().questions(tree, self._config())
        after = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}
        assert before == after

    @pytest.mark.parametrize(
        ("term", "plural"),
        [("phase", "phases"), ("capability", "capabilities"), ("release", "releases")],
    )
    def test_the_plural_of_a_glossary_term_gives_no_finding(self, tmp_path: Path, term: str, plural: str) -> None:
        glossary = self._glossary([f"| {term} | A thing. | |"])
        found = self._ask(tmp_path, {"01-a/a.md": f"# A\n\nThe {plural} and the {term} are here.\n"}, glossary)
        assert found == []
