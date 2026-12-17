from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
import rich.theme

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalUnknownIconError
from hscaffold.core.terminal.output.theme.enums import LineKind, ThemeRole
from hscaffold.core.terminal.output.theme.theme import Theme


class TestTheme:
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
    STYLES: Dict[ThemeRole, str] = {
        ThemeRole.SUCCESS: "green",
        ThemeRole.WARNING: "yellow",
        ThemeRole.ERROR: "red",
        ThemeRole.INFORMATION: "cyan",
        ThemeRole.RUNNING: "blue",
        ThemeRole.MUTED: "bright_black",
        ThemeRole.ACCENT: "bold",
    }

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_kind_gives_its_pinned_icon_word_marker_and_role(self, kind: LineKind) -> None:
        theme = Theme()
        assert (theme.icon(kind), theme.word(kind), theme.marker(kind), theme.role(kind)) == self.PINNED[kind]

    def test_every_kind_has_all_four(self) -> None:
        for table in (Theme.ICONS, Theme.WORDS, Theme.MARKERS, Theme.ROLES):
            assert set(table) == set(LineKind)

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_rich_badge_is_the_icon_then_the_word(self, kind: LineKind) -> None:
        theme = Theme()
        assert theme.badge(kind, plain=False) == f"{theme.icon(kind)} {theme.word(kind)}"

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_plain_badge_is_the_marker_then_the_word(self, kind: LineKind) -> None:
        theme = Theme()
        assert theme.badge(kind, plain=True) == f"{theme.marker(kind)} {theme.word(kind)}"

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_plain_badge_is_ascii_only(self, kind: LineKind) -> None:
        assert Theme().badge(kind, plain=True).isascii()

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_a_rich_badge_always_holds_its_word(self, kind: LineKind) -> None:
        assert Theme().word(kind) in Theme().badge(kind, plain=False)

    def test_every_marker_is_distinct(self) -> None:
        markers = list(Theme.MARKERS.values())
        assert len(set(markers)) == len(markers)

    @pytest.mark.parametrize("command", sorted(COMMANDS))
    def test_a_command_has_its_pinned_icon(self, command: str) -> None:
        assert Theme().command_icon(command) == self.COMMANDS[command]

    def test_there_are_twenty_command_icons(self) -> None:
        assert len(Theme.COMMAND_ICONS) == 20

    def test_an_unknown_command_is_refused_with_exit_code_one(self) -> None:
        with pytest.raises(SETerminalUnknownIconError) as caught:
            Theme().command_icon("nope")
        assert caught.value.exit_code == ExitCode.FAILURE
        assert int(caught.value.exit_code) == 1

    def test_every_icon_lists_the_kind_icons_then_the_command_icons_once_each(self) -> None:
        expected = list(Theme.ICONS.values()) + list(Theme.COMMAND_ICONS.values())
        assert Theme().every_icon() == expected

    @pytest.mark.parametrize("role", list(ThemeRole))
    def test_the_style_of_a_role_is_the_pinned_one(self, role: ThemeRole) -> None:
        assert Theme().style(role) == self.STYLES[role]

    def test_every_role_has_a_style(self) -> None:
        theme = Theme()
        for role in ThemeRole:
            assert theme.style(role)

    def test_the_base_colours_are_exactly_the_sixteen_ansi_names(self) -> None:
        names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
        expected = set(names) | {f"bright_{name}" for name in names}
        assert frozenset(expected) == Theme.BASE_COLOURS
        assert len(Theme.BASE_COLOURS) == 16

    @pytest.mark.parametrize("role", list(ThemeRole))
    def test_the_colour_words_of_a_style_are_base_colours(self, role: ThemeRole) -> None:
        modifiers = {"bold", "dim", "italic", "underline", "reverse"}
        for word in Theme().style(role).split():
            assert word in modifiers or word in Theme.BASE_COLOURS

    def test_no_two_roles_share_a_colour_but_for_bold(self) -> None:
        theme = Theme()
        styles = [theme.style(role) for role in ThemeRole if theme.style(role) != "bold"]
        assert len(styles) == 6
        assert len(set(styles)) == len(styles)

    def test_the_theme_is_a_rich_theme_with_one_entry_per_role(self) -> None:
        theme = Theme().rich_theme()
        assert isinstance(theme, rich.theme.Theme)
        assert set(theme.styles) == {role.value for role in ThemeRole}
