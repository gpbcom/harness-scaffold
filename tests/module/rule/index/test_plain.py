from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.index.index import RuleIndexFile


class TestPlainRuleIndex:
    @staticmethod
    def entry(rule_id: str = "RULE-1") -> RuleEntry:
        return RuleEntry(id=rule_id, title="Tests come first", statement="Write tests first.\nThey fail first.")

    @staticmethod
    def icons_in(text: str) -> List[str]:
        return [icon for icon in DocumentIcons().every_icon() if icon in text]

    def test_the_header_holds_no_icon(self) -> None:
        assert self.icons_in(RuleIndexFile.HEADER) == []

    def test_a_rendered_entry_holds_no_icon(self, tmp_path: Path) -> None:
        text = RuleIndexFile(tmp_path).render_entry(self.entry(), "pages/RULE-1.md")

        assert self.icons_in(text) == []

    def test_a_retired_entry_holds_no_icon(self, tmp_path: Path) -> None:
        entry = RuleEntry(id="RULE-2", title="Old", statement="Gone.", retired=True)

        assert self.icons_in(RuleIndexFile(tmp_path).render_entry(entry, "pages/RULE-2.md")) == []

    def test_the_text_of_a_new_index_holds_no_icon(self, tmp_path: Path) -> None:
        text = RuleIndexFile(tmp_path).append_text(tmp_path / "index.md", self.entry(), "pages/RULE-1.md")

        assert text.startswith("# Rules\n")
        assert self.icons_in(text) == []

    @pytest.mark.parametrize("rule_id", ["RULE-2", "PY-10"])
    def test_an_appended_entry_leaves_the_index_without_icon(self, tmp_path: Path, rule_id: str) -> None:
        path = tmp_path / "index.md"
        path.write_text(
            '# Rules\n\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Title.** Statement.\n', encoding="utf-8"
        )

        text = RuleIndexFile(tmp_path).append_text(path, self.entry(rule_id), f"pages/{rule_id}.md")

        assert self.icons_in(text) == []
