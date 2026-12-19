from __future__ import annotations

from hscaffold.module.spec.change.readme.readme import SpecChangeReadme

README = (
    "# Rules\n\n## Contents\n\n"
    "| Icon | ID | Title | Status |\n| --- | --- | --- | --- |\n"
    "| 📏 | BR-F4-1 | [First rule](br-f4-1-first.md) | ✅ |\n"
    "| 📏 | BR-F4-11 | [Eleventh rule](br-f4-11-eleventh.md) | ✅ |\n"
    "| 📏 | BR-F4-2 | [Second rule](br-f4-2-second.md) | 🔄 |\n"
)


class TestReadme:
    def test_withdrawing_changes_only_the_row_of_the_id(self) -> None:
        result = SpecChangeReadme().withdrawn(README, "BR-F4-1")
        assert result == README.replace(
            "| BR-F4-1 | [First rule](br-f4-1-first.md) | ✅ |", "| BR-F4-1 | [First rule](br-f4-1-first.md) | 🚫 |"
        )

    def test_withdrawing_leaves_an_id_that_merely_starts_the_same(self) -> None:
        result = SpecChangeReadme().withdrawn(README, "BR-F4-1")
        assert "| BR-F4-11 | [Eleventh rule](br-f4-11-eleventh.md) | ✅ |" in result

    def test_retitling_changes_only_the_label_of_the_row_of_the_id(self) -> None:
        result = SpecChangeReadme().retitled(README, "BR-F4-11", "Renamed rule")
        assert result == README.replace("[Eleventh rule]", "[Renamed rule]")

    def test_retitling_leaves_an_id_that_merely_starts_the_same(self) -> None:
        result = SpecChangeReadme().retitled(README, "BR-F4-1", "Renamed rule")
        assert result == README.replace("[First rule]", "[Renamed rule]")
        assert "[Eleventh rule](br-f4-11-eleventh.md)" in result

    def test_withdrawing_with_no_row_of_the_id_returns_the_text_unchanged(self) -> None:
        assert SpecChangeReadme().withdrawn(README, "BR-F4-99") == README

    def test_retitling_with_no_row_of_the_id_returns_the_text_unchanged(self) -> None:
        assert SpecChangeReadme().retitled(README, "BR-F4-99", "Title") == README
