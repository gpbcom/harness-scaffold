from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.rule.exception import SERuleIndexMalformedError
from hscaffold.module.rule.index.index import RuleIndexFile


class TestWithout:
    HEAD = "# Rules\n\nSome prose here.\n\n## A heading\n\n"
    ONE = '- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **First.** One.\n  Continued.\n'
    TEN = '- <a id="rule-10"></a>[**RULE-10**](pages/RULE-10.md) **Tenth.** Ten.\n  More ten.\n'
    TWO = '- <a id="rule-2"></a>[**RULE-2**](pages/RULE-2.md) **Second.** Two.\n'
    TAIL = "\nClosing prose.\n"

    def text(self) -> str:
        return self.HEAD + self.ONE + self.TEN + self.TWO + self.TAIL

    def test_the_entry_leaves_with_its_continuation_lines(self, tmp_path: Path) -> None:
        result = RuleIndexFile(tmp_path).without(self.text(), "RULE-1", "index.md")

        assert result == self.HEAD + self.TEN + self.TWO + self.TAIL

    def test_headings_prose_and_other_entries_keep_their_bytes(self, tmp_path: Path) -> None:
        result = RuleIndexFile(tmp_path).without(self.text(), "RULE-10", "index.md")

        assert result == self.HEAD + self.ONE + self.TWO + self.TAIL

    def test_the_last_entry_leaves_too(self, tmp_path: Path) -> None:
        result = RuleIndexFile(tmp_path).without(self.text(), "RULE-2", "index.md")

        assert result == self.HEAD + self.ONE + self.TEN + self.TAIL

    def test_rule_1_does_not_take_rule_10_away(self, tmp_path: Path) -> None:
        result = RuleIndexFile(tmp_path).without(self.HEAD + self.TEN + self.ONE, "RULE-1", "index.md")

        assert result == self.HEAD + self.TEN

    @pytest.mark.parametrize("rule_id", ["RULE-3", "RULE-100", "OTHER-1"])
    def test_a_text_without_the_entry_comes_back_unchanged(self, tmp_path: Path, rule_id: str) -> None:
        text = self.text()

        assert RuleIndexFile(tmp_path).without(text, rule_id, "index.md") == text

    def test_a_malformed_index_is_refused(self, tmp_path: Path) -> None:
        text = "# Rules\n\n- [**RULE-1**](pages/RULE-1.md) **T.** Statement.\n"

        with pytest.raises(SERuleIndexMalformedError):
            RuleIndexFile(tmp_path).without(text, "RULE-1", "index.md")

    def test_it_writes_no_file(self, tmp_path: Path) -> None:
        RuleIndexFile(tmp_path).without(self.text(), "RULE-1", "index.md")

        assert list(tmp_path.iterdir()) == []
