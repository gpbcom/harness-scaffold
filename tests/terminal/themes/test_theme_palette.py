from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from rich.theme import Theme

# First-party imports
from hscaffold.terminal.themes.enums import ThemeRole
from hscaffold.terminal.themes.theme_palette import ThemePalette


class TestThemePalette:
    PINNED: Dict[ThemeRole, str] = {
        ThemeRole.SUCCESS: "green",
        ThemeRole.WARNING: "yellow",
        ThemeRole.ERROR: "red",
        ThemeRole.INFORMATION: "cyan",
        ThemeRole.RUNNING: "blue",
        ThemeRole.MUTED: "bright_black",
        ThemeRole.ACCENT: "bold",
    }

    @pytest.mark.parametrize("role", list(ThemeRole))
    def test_the_style_of_a_role_is_the_pinned_one(self, role: ThemeRole) -> None:
        assert ThemePalette().style(role) == self.PINNED[role]

    def test_every_role_has_a_style(self) -> None:
        palette = ThemePalette()
        for role in ThemeRole:
            assert palette.style(role)

    def test_the_base_colours_are_exactly_the_sixteen_ansi_names(self) -> None:
        names = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
        expected = set(names) | {f"bright_{name}" for name in names}
        assert frozenset(expected) == ThemePalette.BASE_COLOURS
        assert len(ThemePalette.BASE_COLOURS) == 16

    @pytest.mark.parametrize("role", list(ThemeRole))
    def test_the_colour_words_of_a_style_are_base_colours(self, role: ThemeRole) -> None:
        modifiers = {"bold", "dim", "italic", "underline", "reverse"}
        for word in ThemePalette().style(role).split():
            assert word in modifiers or word in ThemePalette.BASE_COLOURS

    def test_no_two_roles_share_a_colour_but_for_bold(self) -> None:
        palette = ThemePalette()
        styles = [palette.style(role) for role in ThemeRole if palette.style(role) != "bold"]
        assert len(styles) == 6
        assert len(set(styles)) == len(styles)

    def test_the_theme_is_a_rich_theme_with_one_entry_per_role(self) -> None:
        theme = ThemePalette().theme()
        assert isinstance(theme, Theme)
        assert set(theme.styles) == {role.value for role in ThemeRole}
