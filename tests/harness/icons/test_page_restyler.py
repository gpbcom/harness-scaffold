from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Set

import pytest

from bootstrap_harness.tickets.icons.icon_list import IconList
from bootstrap_harness.tickets.icons.models.exceptions import SEIconPageKindUnknown
from bootstrap_harness.tickets.icons.page_restyler import PageRestyler

APP_YAML = """\
document-icons:
  icons:
    - name: ticket
      group: kind
      icon: "🎫"
      words: [ticket]
    - name: technical-capability
      group: kind
      icon: "🧩"
      words: [technical capability]
    - name: use-case
      group: kind
      icon: "🎬"
      words: [use case]
    - name: overview
      group: section
      icon: "📖"
      words: [Overview]
    - name: events
      group: section
      icon: "📆"
      words: [Events]
    - name: notes
      group: section
      icon: "📝"
      words: [Notes]
    - name: done
      group: state
      icon: "✅"
      words: [done, specified]
    - name: awaiting
      group: state
      icon: "🟡"
      words: [Awaiting code review]
    - name: approved
      group: state
      icon: "🟢"
      words: [Approved]
"""

ALIASES: Dict[str, Dict[str, str]] = {
    "headings": {"what to deliver": "overview"},
    "states": {},
    "kinds": {
        "^T\\d+\\.\\d{2}$": "ticket",
        "^T\\d+$": "technical-capability",
        "^UC-F\\d+-\\d+$": "use-case",
    },
}


class TestPageRestyler:
    """Tests of the restyling of a page, on a fixture list of icons."""

    def make_restyler(self, tmp_path: Path) -> PageRestyler:
        """Write the fixture repository under ``tmp_path`` and return a restyler on its list."""
        config = tmp_path / "src" / "hscaffold" / "conf"
        config.mkdir(parents=True)
        (config / "app.yaml").write_text(APP_YAML, encoding="utf-8")
        templates = tmp_path / ".claude" / "skills" / "ticket" / "templates"
        templates.mkdir(parents=True)
        (templates / "document-icons.json").write_text(json.dumps(ALIASES), encoding="utf-8")
        return PageRestyler(IconList(tmp_path))

    def restyle(self, tmp_path: Path, text: str, kind: str = "spec", linked: Set[str] = frozenset()) -> str:
        """Restyle ``text`` with the fixture list."""
        return self.make_restyler(tmp_path).restyle(text, kind, set(linked))

    def test_a_heading_gets_its_icon(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "## Events\n") == "## 📆 Events\n"

    def test_a_level_one_heading_gets_its_icon(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "# Overview\n") == "# 📖 Overview\n"

    def test_a_heading_is_matched_through_its_alias(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "## What to deliver\n") == "## 📖 What to deliver\n"

    def test_a_wrong_leading_icon_of_the_list_is_replaced(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "## 📝 Events\n") == "## 📆 Events\n"

    def test_a_right_icon_is_kept(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "## 📆 Events\n") == "## 📆 Events\n"

    def test_the_title_of_a_ticket_document_gets_the_ticket_icon(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "# Some title\n", kind="ticket") == "# 🎫 Some title\n"

    def test_the_title_of_a_ticket_document_replaces_a_wrong_icon(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "# 📝 Some title\n", kind="ticket") == "# 🎫 Some title\n"

    def test_the_title_of_a_specification_page_is_not_a_ticket(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "# Some title\n", kind="spec") == "# Some title\n"

    @pytest.mark.parametrize(
        ("heading", "expected"),
        [
            ("## UC-F4-10 Create a quote", "## 🎬 UC-F4-10 Create a quote"),
            ("## UC-F4-10: Create a quote", "## 🎬 UC-F4-10: Create a quote"),
            ("## T7 Templates", "## 🧩 T7 Templates"),
            ("## 📝 UC-F4-10 Create a quote", "## 🎬 UC-F4-10 Create a quote"),
        ],
    )
    def test_an_id_led_heading_gets_the_icon_of_its_kind(self, tmp_path: Path, heading: str, expected: str) -> None:
        assert self.restyle(tmp_path, heading + "\n") == expected + "\n"

    def test_a_heading_with_no_entry_is_left_as_it_is(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "## Acceptance criteria\n") == "## Acceptance criteria\n"

    @pytest.mark.parametrize("marks", ["###", "####", "#####"])
    def test_a_heading_of_level_three_or_deeper_is_left_as_it_is(self, tmp_path: Path, marks: str) -> None:
        assert self.restyle(tmp_path, marks + " Events\n") == marks + " Events\n"

    def test_an_anchor_is_added_when_the_slug_is_linked(self, tmp_path: Path) -> None:
        result = self.restyle(tmp_path, "## Events\n", linked={"events"})
        assert result == '## <a id="events"></a>📆 Events\n'

    def test_no_anchor_is_added_when_the_slug_is_not_linked(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "## Events\n", linked={"notes"}) == "## 📆 Events\n"

    def test_no_anchor_is_added_when_the_page_already_holds_that_id(self, tmp_path: Path) -> None:
        text = '<a id="events"></a>\n\n## Events\n'
        assert self.restyle(tmp_path, text, linked={"events"}) == '<a id="events"></a>\n\n## 📆 Events\n'

    def test_an_anchor_already_on_the_heading_is_kept_before_the_icon(self, tmp_path: Path) -> None:
        result = self.restyle(tmp_path, '## <a id="events"></a>Events\n', linked={"events"})
        assert result == '## <a id="events"></a>📆 Events\n'

    def test_an_anchor_is_not_added_twice(self, tmp_path: Path) -> None:
        restyler = self.make_restyler(tmp_path)
        once = restyler.restyle("## Events\n", "spec", {"events"})
        assert restyler.restyle(once, "spec", {"events"}) == once

    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            ("**Status:** done", "**Status:** ✅ done"),
            ("**Status:** 🟢 done", "**Status:** ✅ done"),
            ("**Status:** ✅ done", "**Status:** ✅ done"),
            ("**Plan:** Approved", "**Plan:** 🟢 Approved"),
            ("**Plan:** ✅ Approved", "**Plan:** 🟢 Approved"),
            ("**Push:** Awaiting code review", "**Push:** 🟡 Awaiting code review"),
            ("**Push:** 🟢 Awaiting code review", "**Push:** 🟡 Awaiting code review"),
        ],
    )
    def test_a_state_line_gets_its_state_icon(self, tmp_path: Path, line: str, expected: str) -> None:
        assert self.restyle(tmp_path, line + "\n") == expected + "\n"

    def test_a_state_with_no_entry_is_left_as_it_is(self, tmp_path: Path) -> None:
        assert self.restyle(tmp_path, "**Status:** mystery\n") == "**Status:** mystery\n"

    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            ("- [UC-F4-10 Create](uc.md)", "- [🎬 UC-F4-10 Create](uc.md)"),
            ("- [📝 UC-F4-10 Create](uc.md)", "- [🎬 UC-F4-10 Create](uc.md)"),
            ("- [🎬 UC-F4-10 Create](uc.md)", "- [🎬 UC-F4-10 Create](uc.md)"),
            ("- [T5.31 Icons](t.md) and more", "- [🎫 T5.31 Icons](t.md) and more"),
            ("| [UC-F4-10 Create](uc.md) | text |", "| [🎬 UC-F4-10 Create](uc.md) | text |"),
            ("| [📝 T5.31 Icons](t.md) | text |", "| [🎫 T5.31 Icons](t.md) | text |"),
        ],
    )
    def test_a_listed_item_gets_the_icon_of_its_kind(self, tmp_path: Path, line: str, expected: str) -> None:
        assert self.restyle(tmp_path, line + "\n") == expected + "\n"

    @pytest.mark.parametrize(
        "line",
        ["- [Plain link](a.md)", "- no link at all", "| [Plain link](a.md) | text |", "- text [UC-F4-10 x](a.md)"],
    )
    def test_an_item_whose_link_text_has_no_id_is_left_as_it_is(self, tmp_path: Path, line: str) -> None:
        assert self.restyle(tmp_path, line + "\n") == line + "\n"

    def test_a_fenced_block_is_never_changed(self, tmp_path: Path) -> None:
        text = "```\n## Events\n**Status:** done\n- [UC-F4-10 Create](uc.md)\n```\n"
        assert self.restyle(tmp_path, text, linked={"events"}) == text

    def test_a_tilde_fenced_block_is_never_changed(self, tmp_path: Path) -> None:
        text = "~~~\n## Events\n~~~\n"
        assert self.restyle(tmp_path, text) == text

    def test_an_html_comment_is_never_changed(self, tmp_path: Path) -> None:
        text = "<!--\n## Events\n**Status:** done\n-->\n"
        assert self.restyle(tmp_path, text) == text

    def test_text_after_a_fence_is_changed_again(self, tmp_path: Path) -> None:
        result = self.restyle(tmp_path, "```\n## Events\n```\n\n## Notes\n")
        assert result == "```\n## Events\n```\n\n## 📝 Notes\n"

    def test_other_lines_are_left_as_they_are(self, tmp_path: Path) -> None:
        text = "Some prose with Events and done.\n\n1. one\n2. two\n"
        assert self.restyle(tmp_path, text) == text

    @pytest.mark.parametrize("kind", ["spec", "ticket"])
    def test_restyling_is_idempotent(self, tmp_path: Path, kind: str) -> None:
        text = (
            "# Title\n\n**Status:** done\n**Plan:** Approved\n\n## Events\n\n## 📝 Overview\n\n"
            "- [UC-F4-10 Create](uc.md)\n| [T5.31 Icons](t.md) | x |\n\n```\n## Notes\n```\n\n### Events\n"
        )
        restyler = self.make_restyler(tmp_path)
        once = restyler.restyle(text, kind, {"events", "overview"})
        assert restyler.restyle(once, kind, {"events", "overview"}) == once

    @pytest.mark.parametrize("kind", ["other", "", "Spec", "rule"])
    def test_an_unknown_kind_is_refused(self, tmp_path: Path, kind: str) -> None:
        with pytest.raises(SEIconPageKindUnknown):
            self.restyle(tmp_path, "## Events\n", kind=kind)
