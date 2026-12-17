from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.module.rule.exception import SERuleIndexMalformedError
from hscaffold.module.rule.index.index import RuleIndexFile


class TestRuleIndexFile:
    GOOD = (
        "# Rules\n"
        "\n"
        "Some prose.\n"
        "\n"
        '- <a id="rule-3"></a>[**RULE-3**](pages/RULE-3.md) **Tests come first.** Tasks write their tests.\n'
        "  They fail first.\n"
        "  Then pass.\n"
        '- <a id="rule-5"></a>[**RULE-5**](pages/RULE-5.md) **Old rule.** *Retired.* It no longer applies.\n'
    )

    @staticmethod
    def entry(rule_id: str, statement: str = "A statement.") -> RuleEntry:
        return RuleEntry(id=rule_id, title="A title", statement=statement)

    def test_entries_are_parsed_with_lines_and_retirement(self, tmp_path: Path) -> None:
        entries = RuleIndexFile(tmp_path).parse_entries(self.GOOD, "index.md")

        assert [item.id for item in entries] == ["RULE-3", "RULE-5"]
        assert entries[0].title == "Tests come first"
        assert entries[0].statement == "Tasks write their tests.\nThey fail first.\nThen pass."
        assert [item.line for item in entries] == [5, 8]
        assert [item.retired for item in entries] == [False, True]
        assert entries[1].statement == "It no longer applies."

    @pytest.mark.parametrize(
        ("text", "line"),
        [
            ("# Rules\n\n- [**RULE-1**](pages/RULE-1.md) **T.** Statement.\n", 3),
            ('# Rules\n- <a id="rule-2"></a>[**RULE-1**](pages/RULE-1.md) **T.** Statement.\n', 2),
            (
                '- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **T.** Statement.\n'
                '\n- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **T.** Again.\n',
                3,
            ),
        ],
    )
    def test_a_malformed_index_is_refused_naming_the_line(self, tmp_path: Path, text: str, line: int) -> None:
        with pytest.raises(SERuleIndexMalformedError) as caught:
            RuleIndexFile(tmp_path).parse_entries(text, "index.md")

        assert f"line {line}" in str(caught.value)
        assert "index.md" in str(caught.value)

    def test_the_next_id_follows_the_highest_number(self, tmp_path: Path) -> None:
        entries = [self.entry(f"RULE-{number}") for number in range(1, 13)]

        assert RuleIndexFile(tmp_path).next_id(entries, "RULE") == "RULE-13"

    def test_a_retired_highest_id_is_not_reused(self, tmp_path: Path) -> None:
        entries = RuleIndexFile(tmp_path).parse_entries(self.GOOD, "index.md")

        assert RuleIndexFile(tmp_path).next_id(entries, "RULE") == "RULE-6"

    def test_other_prefixes_are_ignored(self, tmp_path: Path) -> None:
        entries = [self.entry("TKT-9"), self.entry("RULE-2")]

        assert RuleIndexFile(tmp_path).next_id(entries, "RULE") == "RULE-3"
        assert RuleIndexFile(tmp_path).next_id([], "RULE") == "RULE-1"

    def test_entries_of_a_missing_file_are_empty(self, tmp_path: Path) -> None:
        assert RuleIndexFile(tmp_path).entries(tmp_path / "index.md") == []

    def test_append_creates_the_file_with_its_header(self, tmp_path: Path) -> None:
        index = RuleIndexFile(tmp_path)
        path = tmp_path / "rules" / "index.md"
        entry = self.entry("RULE-1", "First line.\nSecond line.")
        link = index.link(path, tmp_path / "rules" / "pages" / "RULE-1.md")

        assert index.append(path, entry, link) is True

        assert link == "pages/RULE-1.md"
        assert path.read_text(encoding="utf-8") == "# Rules\n\n" + index.render_entry(entry, link)
        assert index.entries(path)[0].id == "RULE-1"

    def test_append_adds_at_the_end(self, tmp_path: Path) -> None:
        index = RuleIndexFile(tmp_path)
        path = tmp_path / "index.md"
        path.write_text(self.GOOD.rstrip("\n"), encoding="utf-8")

        index.append(path, self.entry("RULE-6"), "pages/RULE-6.md")

        assert [item.id for item in index.entries(path)] == ["RULE-3", "RULE-5", "RULE-6"]
        assert path.read_text(encoding="utf-8").startswith(self.GOOD)

    def test_append_refuses_a_duplicate_id(self, tmp_path: Path) -> None:
        index = RuleIndexFile(tmp_path)
        path = tmp_path / "index.md"
        path.write_text(self.GOOD, encoding="utf-8")

        with pytest.raises(SERuleIndexMalformedError):
            index.append(path, self.entry("RULE-3"), "pages/RULE-3.md")

        assert path.read_text(encoding="utf-8") == self.GOOD

    def test_render_entry_and_parse_entries_round_trip(self, tmp_path: Path) -> None:
        index = RuleIndexFile(tmp_path)
        entry = self.entry("RULE-7", "One.\nTwo.\nThree.")

        text = index.render_entry(entry, "pages/RULE-7.md")
        parsed = index.parse_entries(text, "index.md")

        assert text.endswith("\n")
        assert parsed[0].id == "RULE-7"
        assert parsed[0].title == "A title"
        assert parsed[0].statement == "One.\nTwo.\nThree."
