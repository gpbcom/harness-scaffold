from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.module.rule.exception import SERuleIndexMalformedError, SERuleStatementTooLongError
from hscaffold.module.rule.index.index import RuleIndexFile


class TestRuleIndexText:
    GOOD = (
        "# Rules\n"
        "\n"
        '- <a id="rule-3"></a>[**RULE-3**](pages/RULE-3.md) **Tests come first.** Tasks write their tests.\n'
        "  They fail first.\n"
    )

    @staticmethod
    def entry(rule_id: str, statement: str = "A statement.") -> RuleEntry:
        return RuleEntry(id=rule_id, title="A title", statement=statement)

    def test_the_text_of_a_new_index_is_its_header_an_empty_line_and_the_entry(self, tmp_path: Path) -> None:
        index = RuleIndexFile(tmp_path)
        entry = self.entry("RULE-1", "One.\nTwo.")

        text = index.append_text(tmp_path / "index.md", entry, "pages/RULE-1.md")

        assert text == RuleIndexFile.HEADER + "\n" + index.render_entry(entry, "pages/RULE-1.md")

    def test_the_text_of_an_existing_index_ends_with_the_new_entry(self, tmp_path: Path) -> None:
        index = RuleIndexFile(tmp_path)
        path = tmp_path / "index.md"
        path.write_text(self.GOOD, encoding="utf-8")
        entry = self.entry("RULE-4")

        text = index.append_text(path, entry, "pages/RULE-4.md")

        assert text == self.GOOD + index.render_entry(entry, "pages/RULE-4.md")

    def test_an_index_with_no_final_line_end_gets_one_before_the_entry(self, tmp_path: Path) -> None:
        index = RuleIndexFile(tmp_path)
        path = tmp_path / "index.md"
        path.write_text(self.GOOD.rstrip("\n"), encoding="utf-8")
        entry = self.entry("RULE-4")

        text = index.append_text(path, entry, "pages/RULE-4.md")

        assert text == self.GOOD + index.render_entry(entry, "pages/RULE-4.md")

    def test_the_text_writes_no_file(self, tmp_path: Path) -> None:
        path = tmp_path / "rules" / "index.md"

        RuleIndexFile(tmp_path).append_text(path, self.entry("RULE-1"), "pages/RULE-1.md")

        assert not path.exists()
        assert not path.parent.exists()

    def test_the_text_leaves_an_existing_index_as_it_is(self, tmp_path: Path) -> None:
        path = tmp_path / "index.md"
        path.write_text(self.GOOD, encoding="utf-8")

        RuleIndexFile(tmp_path).append_text(path, self.entry("RULE-4"), "pages/RULE-4.md")

        assert path.read_text(encoding="utf-8") == self.GOOD

    def test_an_id_the_index_already_holds_is_refused(self, tmp_path: Path) -> None:
        path = tmp_path / "index.md"
        path.write_text(self.GOOD, encoding="utf-8")

        with pytest.raises(SERuleIndexMalformedError):
            RuleIndexFile(tmp_path).append_text(path, self.entry("RULE-3"), "pages/RULE-3.md")

    def test_a_malformed_index_is_refused(self, tmp_path: Path) -> None:
        path = tmp_path / "index.md"
        path.write_text("# Rules\n\n- [**RULE-1**](pages/RULE-1.md) **T.** Statement.\n", encoding="utf-8")

        with pytest.raises(SERuleIndexMalformedError):
            RuleIndexFile(tmp_path).append_text(path, self.entry("RULE-4"), "pages/RULE-4.md")

    def test_an_index_that_is_not_utf_8_is_unreadable(self, tmp_path: Path) -> None:
        path = tmp_path / "index.md"
        path.write_bytes(b"\xff\xfe\x00bad")

        with pytest.raises(SETextFileUnreadable):
            RuleIndexFile(tmp_path).append_text(path, self.entry("RULE-4"), "pages/RULE-4.md")

    @pytest.mark.parametrize("existing", [None, GOOD, GOOD.rstrip("\n")])
    def test_append_writes_exactly_the_text(self, tmp_path: Path, existing: str) -> None:
        index = RuleIndexFile(tmp_path)
        path = tmp_path / "index.md"
        if existing is not None:
            path.write_text(existing, encoding="utf-8")
        entry = self.entry("RULE-4", "Line one.\nLine two.")
        wanted = index.append_text(path, entry, "pages/RULE-4.md")

        assert index.append(path, entry, "pages/RULE-4.md") is True

        assert path.read_text(encoding="utf-8") == wanted

    def test_a_statement_within_the_limit_is_accepted(self, tmp_path: Path) -> None:
        RuleIndexFile(tmp_path).check_length("One.\nTwo.\nThree.", 3)

    def test_a_statement_over_the_limit_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SERuleStatementTooLongError) as caught:
            RuleIndexFile(tmp_path).check_length("One.\nTwo.\nThree.\nFour.", 3)

        assert "4 lines" in str(caught.value)
