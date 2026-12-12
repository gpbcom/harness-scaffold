from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.models.rules.pages.page import RulePage
from hscaffold.modules.rules.exceptions import SERulePageExistsError
from hscaffold.modules.rules.indexes.index_page_file import RulePageFile


class TestRulePageFile:
    @staticmethod
    def page(rule_id: str = "RULE-1") -> RulePage:
        return RulePage(id=rule_id, title="Tests come first", rule="The rule.", why="The why.", check="The check.")

    def test_render_page_gives_the_exact_text(self) -> None:
        assert RulePageFile().render_page(self.page()) == (
            '# <a id="rule-1"></a>RULE-1: Tests come first\n'
            "\n## Rule\n\nThe rule.\n"
            "\n## Why\n\nThe why.\n"
            "\n## Check\n\nThe check.\n"
        )

    def test_a_rendered_page_has_no_missing_part(self) -> None:
        pages = RulePageFile()

        assert pages.missing_parts(pages.render_page(self.page())) == []

    @pytest.mark.parametrize(
        ("text", "missing"),
        [
            ("# T\n\n## Rule\n\nx\n\n## Check\n\ny\n", ["Why"]),
            ("# T\n\n## Rule\n\nx\n", ["Why", "Check"]),
            ("# T\n\n## Rule\n\nx\n\n## Check\n\ny\n\n## Why\n\nz\n", ["Check"]),
            ("", ["Rule", "Why", "Check"]),
        ],
    )
    def test_missing_parts_finds_absent_and_out_of_order_parts(self, text: str, missing: List[str]) -> None:
        assert RulePageFile().missing_parts(text) == missing

    def test_page_path_is_the_id_in_the_folder(self, tmp_path: Path) -> None:
        assert RulePageFile().page_path(tmp_path, "RULE-4") == tmp_path / "RULE-4.md"

    def test_ids_are_sorted_by_number(self, tmp_path: Path) -> None:
        for name in ("RULE-10.md", "RULE-2.md", "RULE-1.md", "notes.txt"):
            (tmp_path / name).write_text("x", encoding="utf-8")

        assert RulePageFile().ids(tmp_path) == ["RULE-1", "RULE-2", "RULE-10"]

    def test_ids_of_a_missing_folder_are_empty(self, tmp_path: Path) -> None:
        assert RulePageFile().ids(tmp_path / "none") == []

    def test_add_writes_a_new_page(self, tmp_path: Path) -> None:
        pages = RulePageFile()
        path = pages.page_path(tmp_path, "RULE-1")

        assert pages.add(path, self.page()) is True
        assert path.read_text(encoding="utf-8") == pages.render_page(self.page())

    def test_add_refuses_an_existing_page_and_writes_nothing(self, tmp_path: Path) -> None:
        pages = RulePageFile()
        path = pages.page_path(tmp_path, "RULE-1")
        path.write_text("mine\n", encoding="utf-8")

        with pytest.raises(SERulePageExistsError) as caught:
            pages.add(path, self.page())

        assert str(path) in str(caught.value)
        assert path.read_text(encoding="utf-8") == "mine\n"
