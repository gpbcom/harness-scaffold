from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, Optional

# Third-party imports
from rich.theme import Theme

# First-party imports
from hscaffold.terminal.themes.enums import ThemeRole


class ThemePalette:
    """The one colour theme of the engine, made of the 16 base ANSI colours so that a terminal's own theme shows.

    Attributes:
        STYLES (ClassVar[Dict[ThemeRole, str]]): The rich style of each role.
        BASE_COLOURS (ClassVar[FrozenSet[str]]): The 16 base ANSI colour names of rich.
        logger (Logger): Logger of the palette.
    """

    STYLES: ClassVar[Dict[ThemeRole, str]] = {
        ThemeRole.SUCCESS: "green",
        ThemeRole.WARNING: "yellow",
        ThemeRole.ERROR: "red",
        ThemeRole.INFORMATION: "cyan",
        ThemeRole.RUNNING: "blue",
        ThemeRole.MUTED: "bright_black",
        ThemeRole.ACCENT: "bold",
    }
    BASE_COLOURS: ClassVar[FrozenSet[str]] = frozenset(
        {
            "black",
            "red",
            "green",
            "yellow",
            "blue",
            "magenta",
            "cyan",
            "white",
            "bright_black",
            "bright_red",
            "bright_green",
            "bright_yellow",
            "bright_blue",
            "bright_magenta",
            "bright_cyan",
            "bright_white",
        }
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the palette.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def style(self, role: ThemeRole) -> str:
        """Return the rich style of a role.

        Args:
            role (ThemeRole): The role.

        Returns:
            str: The style, such as ``green``.
        """
        return type(self).STYLES[role]

    def theme(self) -> Theme:
        """Build the rich theme, one style per role named by the role's value.

        Returns:
            Theme: The theme.
        """
        styles = {role.value: style for role, style in type(self).STYLES.items()}
        self.logger.debug("Built a theme of %d styles.", len(styles))
        return Theme(styles, inherit=False)
