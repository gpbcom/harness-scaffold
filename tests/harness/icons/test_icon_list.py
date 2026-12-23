from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Optional

import pytest

from bootstrap_harness.tickets.icons.icon_list import IconList
from bootstrap_harness.tickets.icons.models.exceptions import SEIconListUnknownEntry, SEIconListUnreadable
from bootstrap_harness.tickets.icons.models.icon_entry import IconEntry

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
    - name: decision
      group: kind
      icon: "⚖️"
      words: [decision]
    - name: events
      group: section
      icon: "📆"
      words: [Events, Event log]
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
    "headings": {"what to deliver": "notes"},
    "states": {"awaiting approval": "awaiting"},
    "kinds": {
        "^T\\d+\\.\\d{2}$": "ticket",
        "^T\\d+.*$": "technical-capability",
        "^UC-F\\d+-\\d+$": "use-case",
        "^D\\d+$": "decision",
    },
}


class TestIconList:
    """Tests of the list of icons read from a fixture repository."""

    def make_root(self, tmp_path: Path, aliases: Optional[Dict[str, Dict[str, str]]] = None) -> Path:
        """Write the fixture repository under ``tmp_path`` and return its root."""
        config = tmp_path / "src" / "hscaffold" / "conf"
        config.mkdir(parents=True)
        (config / "app.yaml").write_text(APP_YAML, encoding="utf-8")
        templates = tmp_path / ".claude" / "skills" / "ticket" / "templates"
        templates.mkdir(parents=True)
        data = ALIASES if aliases is None else aliases
        (templates / "document-icons.json").write_text(json.dumps(data), encoding="utf-8")
        return tmp_path

    def test_entries_are_read_in_order(self, tmp_path: Path) -> None:
        icons = IconList(self.make_root(tmp_path))
        names = [entry.name for entry in icons.entries()]
        assert names == [
            "ticket",
            "technical-capability",
            "use-case",
            "decision",
            "events",
            "notes",
            "done",
            "awaiting",
            "approved",
        ]

    def test_an_entry_holds_its_name_group_icon_and_words(self, tmp_path: Path) -> None:
        icons = IconList(self.make_root(tmp_path))
        assert icons.entries()[4] == IconEntry("events", "section", "📆", ("Events", "Event log"))

    def test_the_icon_of_a_name_is_returned(self, tmp_path: Path) -> None:
        assert IconList(self.make_root(tmp_path)).icon_of("events") == "📆"

    def test_the_icon_of_an_unknown_name_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEIconListUnknownEntry, match="nothing-here"):
            IconList(self.make_root(tmp_path)).icon_of("nothing-here")

    def test_every_icon_is_listed_in_order(self, tmp_path: Path) -> None:
        icons = IconList(self.make_root(tmp_path)).every_icon()
        assert icons == ["🎫", "🧩", "🎬", "⚖️", "📆", "📝", "✅", "🟡", "🟢"]

    @pytest.mark.parametrize("words", ["Events", "events", "  EVENTS ", "event log", "Event    LOG"])
    def test_a_heading_is_matched_by_casefolded_words_with_spaces_collapsed(self, tmp_path: Path, words: str) -> None:
        entry = IconList(self.make_root(tmp_path)).for_heading(words)
        assert entry is not None
        assert entry.name == "events"

    def test_a_heading_falls_back_to_its_alias(self, tmp_path: Path) -> None:
        entry = IconList(self.make_root(tmp_path)).for_heading("What  to Deliver")
        assert entry is not None
        assert entry.name == "notes"

    def test_a_heading_with_no_entry_nor_alias_gives_nothing(self, tmp_path: Path) -> None:
        assert IconList(self.make_root(tmp_path)).for_heading("Acceptance criteria") is None

    def test_an_alias_naming_no_entry_is_refused_and_named(self, tmp_path: Path) -> None:
        root = self.make_root(tmp_path, {"headings": {"odd words": "ghost"}, "states": {}, "kinds": {}})
        with pytest.raises(SEIconListUnknownEntry, match="ghost"):
            IconList(root).for_heading("odd words")

    @pytest.mark.parametrize("words", ["done", "Done", "SPECIFIED", "awaiting   code review"])
    def test_a_state_is_matched_among_the_state_entries(self, tmp_path: Path, words: str) -> None:
        entry = IconList(self.make_root(tmp_path)).for_state(words)
        assert entry is not None
        assert entry.group == "state"

    def test_a_state_ignores_entries_of_other_groups(self, tmp_path: Path) -> None:
        assert IconList(self.make_root(tmp_path)).for_state("events") is None

    def test_a_state_falls_back_to_its_alias(self, tmp_path: Path) -> None:
        entry = IconList(self.make_root(tmp_path)).for_state("Awaiting approval")
        assert entry is not None
        assert entry.name == "awaiting"

    def test_a_state_alias_naming_no_entry_is_refused(self, tmp_path: Path) -> None:
        root = self.make_root(tmp_path, {"headings": {}, "states": {"odd": "ghost"}, "kinds": {}})
        with pytest.raises(SEIconListUnknownEntry, match="ghost"):
            IconList(root).for_state("odd")

    @pytest.mark.parametrize(
        ("spec_id", "name"),
        [
            ("T5.31", "ticket"),
            ("T7", "technical-capability"),
            ("UC-F4-10", "use-case"),
            ("D53", "decision"),
        ],
    )
    def test_an_id_takes_the_entry_of_its_pattern(self, tmp_path: Path, spec_id: str, name: str) -> None:
        entry = IconList(self.make_root(tmp_path)).for_kind(spec_id)
        assert entry is not None
        assert entry.name == name

    def test_the_first_pattern_in_file_order_wins(self, tmp_path: Path) -> None:
        entry = IconList(self.make_root(tmp_path)).for_kind("T5.31")
        assert entry is not None
        assert entry.name == "ticket"

    @pytest.mark.parametrize("spec_id", ["X-T7", "UC-F4", "hello", ""])
    def test_an_id_matching_no_pattern_gives_nothing(self, tmp_path: Path, spec_id: str) -> None:
        assert IconList(self.make_root(tmp_path)).for_kind(spec_id) is None

    def test_a_kind_alias_naming_no_entry_is_refused(self, tmp_path: Path) -> None:
        root = self.make_root(tmp_path, {"headings": {}, "states": {}, "kinds": {"^X\\d+$": "ghost"}})
        with pytest.raises(SEIconListUnknownEntry, match="ghost"):
            IconList(root).for_kind("X1")

    def test_a_missing_app_yaml_is_unreadable(self, tmp_path: Path) -> None:
        root = self.make_root(tmp_path)
        (root / "src" / "hscaffold" / "conf" / "app.yaml").unlink()
        with pytest.raises(SEIconListUnreadable):
            IconList(root).entries()

    def test_an_app_yaml_that_is_not_yaml_is_unreadable(self, tmp_path: Path) -> None:
        root = self.make_root(tmp_path)
        (root / "src" / "hscaffold" / "conf" / "app.yaml").write_text("a: [unclosed\n", encoding="utf-8")
        with pytest.raises(SEIconListUnreadable):
            IconList(root).entries()

    def test_an_app_yaml_without_the_section_is_unreadable(self, tmp_path: Path) -> None:
        root = self.make_root(tmp_path)
        (root / "src" / "hscaffold" / "conf" / "app.yaml").write_text("other:\n  key: 1\n", encoding="utf-8")
        with pytest.raises(SEIconListUnreadable):
            IconList(root).entries()

    def test_a_missing_aliases_file_is_unreadable(self, tmp_path: Path) -> None:
        root = self.make_root(tmp_path)
        (root / ".claude" / "skills" / "ticket" / "templates" / "document-icons.json").unlink()
        with pytest.raises(SEIconListUnreadable):
            IconList(root).for_heading("Events")

    def test_an_aliases_file_that_is_not_json_is_unreadable(self, tmp_path: Path) -> None:
        root = self.make_root(tmp_path)
        (root / ".claude" / "skills" / "ticket" / "templates" / "document-icons.json").write_text(
            "{not json", encoding="utf-8"
        )
        with pytest.raises(SEIconListUnreadable):
            IconList(root).for_heading("Events")

    def test_nothing_is_read_before_it_is_asked(self, tmp_path: Path) -> None:
        IconList(tmp_path)
