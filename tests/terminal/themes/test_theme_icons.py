from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.terminal.exceptions import SETerminalUnknownIconError
from hscaffold.terminal.themes.enums import LineKind, ThemeRole
from hscaffold.terminal.themes.theme_icons import ThemeIcons


class TestThemeIcons:
    PINNED = {
        LineKind.DONE: ("✅", "done", "[ok]", ThemeRole.SUCCESS),
        LineKind.FAILED: ("❌", "failed", "[x]", ThemeRole.ERROR),
        LineKind.WARNING: ("⚠️", "warning", "[!]", ThemeRole.WARNING),
        LineKind.INFORMATION: ("\u2139\ufe0f", "information", "[i]", ThemeRole.INFORMATION),
        LineKind.WAITING: ("⏳", "waiting", "[..]", ThemeRole.MUTED),
        LineKind.RUNNING: ("🔄", "running", "[>]", ThemeRole.RUNNING),
        LineKind.SKIPPED: ("⏭️", "skipped", "[skip]", ThemeRole.MUTED),
        LineKind.REFUSED: ("🔒", "refused", "[lock]", ThemeRole.WARNING),
        LineKind.NEXT_STEP: ("💡", "next step", "[next]", ThemeRole.INFORMATION),
    }
    COMMANDS: Dict[str, str] = {
        "init": "🧰",
        "adopt": "🔍",
        "upgrade": "♻️",
        "doctor": "🩺",
        "uninstall": "🗑️",
        "interview": "🎤",
        "spec": "📚",
        "rule": "📏",
        "hook": "🪝",
        "ticket": "🎫",
        "board": "🗂️",
        "release": "🚀",
        "qa": "🕵️",
        "credentials": "🔐",
        "team": "👥",
        "config": "⚙️",
        "add": "♻️",
        "remove": "♻️",
        "override": "♻️",
        "unmanage": "♻️",
    }

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_kind_gives_its_pinned_icon_word_marker_and_role(self, kind: LineKind) -> None:
        icons = ThemeIcons()
        assert (icons.icon(kind), icons.word(kind), icons.marker(kind), icons.role(kind)) == self.PINNED[kind]

    def test_every_kind_has_all_four(self) -> None:
        for table in (ThemeIcons.ICONS, ThemeIcons.WORDS, ThemeIcons.MARKERS, ThemeIcons.ROLES):
            assert set(table) == set(LineKind)

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_rich_badge_is_the_icon_then_the_word(self, kind: LineKind) -> None:
        icons = ThemeIcons()
        assert icons.badge(kind, plain=False) == f"{icons.icon(kind)} {icons.word(kind)}"

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_plain_badge_is_the_marker_then_the_word(self, kind: LineKind) -> None:
        icons = ThemeIcons()
        assert icons.badge(kind, plain=True) == f"{icons.marker(kind)} {icons.word(kind)}"

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_plain_badge_is_ascii_only(self, kind: LineKind) -> None:
        assert ThemeIcons().badge(kind, plain=True).isascii()

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_rich_badge_always_holds_its_word(self, kind: LineKind) -> None:
        assert ThemeIcons().word(kind) in ThemeIcons().badge(kind, plain=False)

    def test_every_marker_is_distinct(self) -> None:
        markers = list(ThemeIcons.MARKERS.values())
        assert len(set(markers)) == len(markers)

    @pytest.mark.parametrize("command", sorted(COMMANDS))
    def test_a_command_has_its_pinned_icon(self, command: str) -> None:
        assert ThemeIcons().command_icon(command) == self.COMMANDS[command]

    def test_there_are_twenty_command_icons(self) -> None:
        assert len(ThemeIcons.COMMAND_ICONS) == 20

    def test_an_unknown_command_is_refused_with_exit_code_one(self) -> None:
        with pytest.raises(SETerminalUnknownIconError) as caught:
            ThemeIcons().command_icon("nope")
        assert caught.value.exit_code == ExitCode.FAILURE
        assert int(caught.value.exit_code) == 1

    def test_every_icon_lists_the_kind_icons_then_the_command_icons_once_each(self) -> None:
        expected = list(ThemeIcons.ICONS.values()) + list(ThemeIcons.COMMAND_ICONS.values())
        assert ThemeIcons().every_icon() == expected
