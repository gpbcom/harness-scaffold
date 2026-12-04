from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.terminal.exceptions import SETerminalUnknownIconError
from hscaffold.terminal.themes.enums import LineKind, ThemeRole


class ThemeIcons:
    """The one icon set of the engine: an icon, a word, a plain marker and a colour role for each kind of line.

    Attributes:
        ICONS (ClassVar[Dict[LineKind, str]]): The emoji of each kind of line.
        WORDS (ClassVar[Dict[LineKind, str]]): The word of each kind of line, always shown beside its icon.
        MARKERS (ClassVar[Dict[LineKind, str]]): The ASCII marker that replaces the icon in plain output.
        ROLES (ClassVar[Dict[LineKind, ThemeRole]]): The colour role of each kind of line.
        COMMAND_ICONS (ClassVar[Dict[str, str]]): The emoji of each command.
        logger (Logger): Logger of the icon set.
    """

    ICONS: ClassVar[Dict[LineKind, str]] = {
        LineKind.DONE: "✅",
        LineKind.FAILED: "❌",
        LineKind.WARNING: "⚠️",
        LineKind.INFORMATION: "ℹ️",
        LineKind.WAITING: "⏳",
        LineKind.RUNNING: "🔄",
        LineKind.SKIPPED: "⏭️",
        LineKind.REFUSED: "🔒",
        LineKind.NEXT_STEP: "💡",
    }
    WORDS: ClassVar[Dict[LineKind, str]] = {
        LineKind.DONE: "done",
        LineKind.FAILED: "failed",
        LineKind.WARNING: "warning",
        LineKind.INFORMATION: "information",
        LineKind.WAITING: "waiting",
        LineKind.RUNNING: "running",
        LineKind.SKIPPED: "skipped",
        LineKind.REFUSED: "refused",
        LineKind.NEXT_STEP: "next step",
    }
    MARKERS: ClassVar[Dict[LineKind, str]] = {
        LineKind.DONE: "[ok]",
        LineKind.FAILED: "[x]",
        LineKind.WARNING: "[!]",
        LineKind.INFORMATION: "[i]",
        LineKind.WAITING: "[..]",
        LineKind.RUNNING: "[>]",
        LineKind.SKIPPED: "[skip]",
        LineKind.REFUSED: "[lock]",
        LineKind.NEXT_STEP: "[next]",
    }
    ROLES: ClassVar[Dict[LineKind, ThemeRole]] = {
        LineKind.DONE: ThemeRole.SUCCESS,
        LineKind.FAILED: ThemeRole.ERROR,
        LineKind.WARNING: ThemeRole.WARNING,
        LineKind.INFORMATION: ThemeRole.INFORMATION,
        LineKind.WAITING: ThemeRole.MUTED,
        LineKind.RUNNING: ThemeRole.RUNNING,
        LineKind.SKIPPED: ThemeRole.MUTED,
        LineKind.REFUSED: ThemeRole.WARNING,
        LineKind.NEXT_STEP: ThemeRole.INFORMATION,
    }
    COMMAND_ICONS: ClassVar[Dict[str, str]] = {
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

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the icon set.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def icon(self, kind: LineKind) -> str:
        """Return the emoji of a kind of line.

        Args:
            kind (LineKind): The kind.

        Returns:
            str: The emoji.
        """
        return type(self).ICONS[kind]

    def word(self, kind: LineKind) -> str:
        """Return the word of a kind of line.

        Args:
            kind (LineKind): The kind.

        Returns:
            str: The word.
        """
        return type(self).WORDS[kind]

    def marker(self, kind: LineKind) -> str:
        """Return the plain ASCII marker of a kind of line.

        Args:
            kind (LineKind): The kind.

        Returns:
            str: The marker.
        """
        return type(self).MARKERS[kind]

    def role(self, kind: LineKind) -> ThemeRole:
        """Return the colour role of a kind of line.

        Args:
            kind (LineKind): The kind.

        Returns:
            ThemeRole: The role.
        """
        return type(self).ROLES[kind]

    def badge(self, kind: LineKind, plain: bool) -> str:
        """Return the icon or marker of a kind of line, then its word.

        Args:
            kind (LineKind): The kind.
            plain (bool): Whether to use the ASCII marker instead of the emoji.

        Returns:
            str: The badge, such as ``✅ done`` or ``[ok] done``.
        """
        lead = self.marker(kind) if plain else self.icon(kind)
        self.logger.debug("Built the %s badge of %s.", "plain" if plain else "rich", kind.value)
        return f"{lead} {self.word(kind)}"

    def command_icon(self, command: str) -> str:
        """Return the emoji of a command.

        Args:
            command (str): The command name.

        Returns:
            str: The emoji.

        Raises:
            SETerminalUnknownIconError: When the command has no icon.
        """
        icons = type(self).COMMAND_ICONS
        if command not in icons:
            self.logger.error("No icon for the command %r.", command)
            raise SETerminalUnknownIconError(
                f"The command {command!r} has no icon.",
                f"Use one of the commands that have one: {', '.join(sorted(icons))}.",
            )
        return icons[command]

    def every_icon(self) -> List[str]:
        """List the icons of the kinds of line, then those of the commands.

        Returns:
            List[str]: The values of ``ICONS`` then of ``COMMAND_ICONS``.
        """
        return list(type(self).ICONS.values()) + list(type(self).COMMAND_ICONS.values())
