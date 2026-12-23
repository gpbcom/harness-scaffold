from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.module.spec.duplicate.edit.edit import DuplicateEdits
from hscaffold.module.spec.glossary.page.page import GlossaryPage
from tests.module.spec.duplicate.edit.edit.helpers import a_pair, a_tree, the_two_entities

GLOSSARY = """# Glossary

| Term | Definition | Also called |
| --- | --- | --- |
| Supplier | Someone who sells. | vendor |
| `Customer` | Someone who buys. | client, buyer |
| Order | A request. |  |
"""


class TestAliasEdit:
    def _edit(self, root: Path, first_name: str, second_name: str, text: str = GLOSSARY) -> Optional[ClarificationEdit]:
        tree = a_tree(root, {**the_two_entities(), GlossaryPage.DEFAULT_PAGE: text})
        return DuplicateEdits(tree).alias(a_pair(), first_name, second_name)

    def _cells(self, line: str) -> List[str]:
        return [cell.strip() for cell in line.strip().strip("|").split("|")]

    def _aliases(self, line: str) -> List[str]:
        return [each.strip() for each in self._cells(line)[2].split(GlossaryPage.ALIAS_SEPARATOR)]

    def test_the_second_name_is_added_after_the_aliases_of_the_row(self, tmp_path: Path) -> None:
        edit = self._edit(tmp_path, "Customer", "Patron")
        assert edit is not None
        assert edit.page == GlossaryPage.DEFAULT_PAGE
        assert edit.line == 6
        assert edit.before == "| `Customer` | Someone who buys. | client, buyer |"
        assert self._cells(edit.after)[:2] == ["`Customer`", "Someone who buys."]
        assert self._aliases(edit.after) == ["client", "buyer", "Patron"]
        assert edit.after.count("|") == edit.before.count("|")

    def test_an_empty_aliases_cell_holds_the_second_name_alone(self, tmp_path: Path) -> None:
        edit = self._edit(tmp_path, "Order", "Purchase")
        assert edit is not None
        assert edit.line == 7
        assert self._cells(edit.after) == ["Order", "A request.", "Purchase"]

    @pytest.mark.parametrize("name", ["customers", "CUSTOMER.", "Customer's"])
    def test_the_term_is_matched_with_case_plural_and_punctuation_set_aside(self, tmp_path: Path, name: str) -> None:
        edit = self._edit(tmp_path, name, "Patron")
        assert edit is not None
        assert edit.line == 6

    def test_the_glossary_given_to_the_constructor_is_edited(self, tmp_path: Path) -> None:
        tree = a_tree(tmp_path, {**the_two_entities(), "terms/words.md": GLOSSARY})
        edits = DuplicateEdits(tree, glossary=GlossaryPage(tree, "terms/words.md"))
        edit = edits.alias(a_pair(), "Customer", "Patron")
        assert edit is not None
        assert edit.page == "terms/words.md"

    def test_no_glossary_page_gives_no_edit(self, tmp_path: Path) -> None:
        tree = a_tree(tmp_path, the_two_entities())
        assert DuplicateEdits(tree).alias(a_pair(), "Customer", "Patron") is None

    def test_an_unreadable_glossary_page_gives_no_edit(self, tmp_path: Path) -> None:
        assert self._edit(tmp_path, "Customer", "Patron", "# Glossary\n\nNo table here.\n") is None

    def test_no_row_for_the_term_gives_no_edit(self, tmp_path: Path) -> None:
        assert self._edit(tmp_path, "Invoice", "Bill") is None

    def test_a_table_with_no_aliases_column_gives_no_edit(self, tmp_path: Path) -> None:
        text = "# Glossary\n\n| Term | Definition |\n| --- | --- |\n| Customer | Someone who buys. |\n"
        assert self._edit(tmp_path, "Customer", "Patron", text) is None
