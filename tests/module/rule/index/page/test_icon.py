from __future__ import annotations

from typing import List

import pytest

from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.document.icon.enums import DocumentIconGroup
from hscaffold.model.module.document.icon.icon import DocumentIcon
from hscaffold.model.module.rule.page.page import RulePage
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.index.page.page import RulePageFile


class TestRulePageIcons:
    @staticmethod
    def page() -> RulePage:
        return RulePage(id="RULE-1", title="Tests come first", rule="The rule.", why="The why.", check="The check.")

    @staticmethod
    def changed_icons() -> DocumentIcons:
        catalog = DocumentIconCatalog(
            icons=[
                DocumentIcon(name="rule", group=DocumentIconGroup.KIND, icon="⭐", words=["Rule"]),
                DocumentIcon(name="why", group=DocumentIconGroup.SECTION, icon="🔥", words=["Why"]),
                DocumentIcon(name="enforcement", group=DocumentIconGroup.SECTION, icon="🔒", words=["Check"]),
            ]
        )
        return DocumentIcons(catalog=catalog)

    def test_render_page_writes_the_title_and_the_parts_with_their_icons(self) -> None:
        assert RulePageFile().render_page(self.page()) == (
            '# <a id="rule-1"></a>📏 RULE-1: Tests come first\n'
            "\n## 📏 Rule\n\nThe rule.\n"
            "\n## 💭 Why\n\nThe why.\n"
            "\n## 🛡️ Check\n\nThe check.\n"
        )

    def test_the_parts_entries_are_rule_why_and_enforcement(self) -> None:
        assert RulePageFile.PART_ENTRIES == ("rule", "why", "enforcement")

    def test_a_page_with_icons_has_no_missing_part(self) -> None:
        pages = RulePageFile()

        assert pages.missing_parts(pages.render_page(self.page())) == []

    def test_a_page_written_before_without_icons_has_no_missing_part(self) -> None:
        text = '# <a id="rule-1"></a>RULE-1: T\n\n## Rule\n\nx\n\n## Why\n\ny\n\n## Check\n\nz\n'

        assert RulePageFile().missing_parts(text) == []

    @pytest.mark.parametrize(
        ("text", "missing"),
        [
            ("# T\n\n## 📏 Rule\n\nx\n\n## 🛡️ Check\n\ny\n", ["Why"]),
            ("# T\n\n## 📏 Rule\n\nx\n", ["Why", "Check"]),
            ("# T\n\n## 📏 Rule\n\nx\n\n## 🛡️ Check\n\ny\n\n## 💭 Why\n\nz\n", ["Check"]),
            ("# T\n\n## Rule\n\nx\n\n## 💭 Why\n\ny\n\n### 🛡️ Check\n\nz\n", ["Check"]),
        ],
    )
    def test_missing_parts_still_names_a_missing_or_misplaced_part(self, text: str, missing: List[str]) -> None:
        assert RulePageFile().missing_parts(text) == missing

    def test_a_page_file_on_a_changed_catalog_writes_the_new_icons(self) -> None:
        text = RulePageFile(icons=self.changed_icons()).render_page(self.page())

        assert text.startswith('# <a id="rule-1"></a>⭐ RULE-1: Tests come first\n')
        assert "\n## ⭐ Rule\n" in text
        assert "\n## 🔥 Why\n" in text
        assert "\n## 🔒 Check\n" in text
        assert "📏" not in text

    def test_a_page_of_a_changed_catalog_has_no_missing_part(self) -> None:
        pages = RulePageFile(icons=self.changed_icons())

        assert pages.missing_parts(pages.render_page(self.page())) == []
