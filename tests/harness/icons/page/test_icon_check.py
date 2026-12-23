from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.tickets.icons.models.exceptions import SEIconPageKindUnknown
from tests.harness.icons.page.helpers import make_check, make_pair


class TestIconCheck:
    """Tests of the icon check, on a fixture list of icons."""

    def test_a_bare_heading_is_reported_with_its_line(self, tmp_path: Path) -> None:
        problems = make_check(tmp_path).problems("Intro\n\n## Events\n", "spec")
        assert len(problems) == 1
        assert problems[0].startswith("line 3: ")
        assert problems[0].endswith("## Events")

    def test_a_wrong_icon_is_reported(self, tmp_path: Path) -> None:
        problems = make_check(tmp_path).problems("## 📝 Events\n", "spec")
        assert len(problems) == 1
        assert problems[0].startswith("line 1: ")

    def test_a_heading_with_no_entry_is_reported_with_its_words(self, tmp_path: Path) -> None:
        problems = make_check(tmp_path).problems("## Acceptance criteria\n", "spec")
        assert len(problems) == 1
        assert problems[0].startswith("line 1: no entry of the list for the heading words Acceptance criteria")

    @pytest.mark.parametrize("line", ["**Status:** done", "**Plan:** 🟡 Approved", "**Push:** Awaiting code review"])
    def test_a_bare_or_wrong_state_is_reported(self, tmp_path: Path, line: str) -> None:
        problems = make_check(tmp_path).problems(f"\n{line}\n", "ticket")
        assert len(problems) == 1
        assert problems[0].startswith("line 2: ")

    @pytest.mark.parametrize("line", ["- [UC-F4-10 Create](uc.md)", "- [📝 UC-F4-10 Create](uc.md)"])
    def test_a_listed_item_with_no_or_a_wrong_kind_icon_is_reported(self, tmp_path: Path, line: str) -> None:
        problems = make_check(tmp_path).problems(f"{line}\n", "spec")
        assert len(problems) == 1
        assert problems[0].startswith("line 1: ")
        assert problems[0].endswith(line)

    def test_a_table_cell_link_is_judged_like_a_listed_item(self, tmp_path: Path) -> None:
        problems = make_check(tmp_path).problems("| [T5.31 Icons](t.md) | text |\n", "spec")
        assert len(problems) == 1

    def test_the_title_of_a_ticket_document_needs_the_ticket_icon(self, tmp_path: Path) -> None:
        assert len(make_check(tmp_path).problems("# Some title\n", "ticket")) == 1

    def test_a_restyled_page_has_no_problem(self, tmp_path: Path) -> None:
        check, restyler = make_pair(tmp_path)
        text = (
            "# Some title\n\n**Status:** done\n\n## Events\n\n## What to deliver\n\n"
            "- [UC-F4-10 Create](uc.md)\n- [T5.31 Icons](t.md)\n\n### Detail\n"
        )
        restyled = restyler.restyle(text, "ticket", set())
        assert check.problems(restyled, "ticket") == []

    def test_a_placeholder_counts_as_words(self, tmp_path: Path) -> None:
        problems = make_check(tmp_path).problems("## {{ title }}\n", "spec")
        assert problems[0].startswith("line 1: no entry of the list for the heading words {{ title }}")

    def test_a_heading_of_level_three_is_not_judged(self, tmp_path: Path) -> None:
        assert make_check(tmp_path).problems("### Events\n#### Whatever\n", "spec") == []

    def test_a_fenced_block_is_not_judged(self, tmp_path: Path) -> None:
        assert make_check(tmp_path).problems("```\n## Events\n```\n", "spec") == []

    def test_an_unknown_kind_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEIconPageKindUnknown):
            make_check(tmp_path).problems("## 📆 Events\n", "memo")

    def test_plain_removes_icons_and_anchor_tags(self, tmp_path: Path) -> None:
        text = '## <a id="events"></a>📆 Events\n\n**Status:** ✅ done\n- [🎬 UC-F4-10 Create](uc.md)\n'
        expected = "## Events\n\n**Status:** done\n- [UC-F4-10 Create](uc.md)\n"
        assert make_check(tmp_path).plain(text) == expected

    def test_same_text_is_true_for_a_page_and_its_restyled_copy(self, tmp_path: Path) -> None:
        check, restyler = make_pair(tmp_path)
        text = "## Events\n\n**Status:** done\n\n- [UC-F4-10 Create](uc.md)\n"
        restyled = restyler.restyle(text, "spec", {"events"})
        assert restyled != text
        assert check.same_text(text, restyled) is True

    def test_same_text_is_false_when_a_word_changed(self, tmp_path: Path) -> None:
        check = make_check(tmp_path)
        assert check.same_text("## Events\n\nOne line.\n", "## 📆 Events\n\nAnother line.\n") is False
