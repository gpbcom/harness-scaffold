from __future__ import annotations

# Standard library imports
import re
import unicodedata
from typing import ClassVar, Optional, Sequence


class MarkdownHeadingWords:
    """A Markdown heading read by its words, so that adding an icon to it breaks nothing.

    Attributes:
        HEADING (re.Pattern[str]): A heading line, with its ``#`` marks and its text.
        ANCHOR (re.Pattern[str]): An ``<a id="..."></a>`` tag.
        ICON_CATEGORIES (frozenset): The Unicode categories of an icon character, ``So`` and ``Sk``.
        ICON_JOINERS (str): The characters that belong to an icon: the variation selector, the zero-width joiner
            and the keycap.

    Notes:
        - An icon is a leading run of characters of an icon category or an icon joiner, followed by one space.
        - The list of icons is never written down, so a new emoji needs no change.
        - The class is silent, because it runs for every heading of every page.
    """

    HEADING: ClassVar[re.Pattern[str]] = re.compile(r"^(#{1,6}) (.*)$")
    ANCHOR: ClassVar[re.Pattern[str]] = re.compile(r"<a id=\"[^\"]*\"></a>")
    ICON_CATEGORIES: ClassVar[frozenset] = frozenset({"So", "Sk"})
    ICON_JOINERS: ClassVar[str] = "\ufe0f\u200d\u20e3"

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, heading: str) -> str:
        """Return a heading without its ``#`` marks and its anchor tags, stripped.

        Args:
            heading (str): A heading line or its text.

        Returns:
            str: The text after the marks and the anchors.

        Notes:
            - Runs for every heading: its outcome is logged by the check that reads the page.
        """
        found = self.HEADING.match(heading)
        text = found.group(2) if found else heading
        return self.ANCHOR.sub("", text).strip()

    def _icon_length(self, text: str) -> int:
        """Return the length of the icon that opens a text, or 0 when it has none.

        Args:
            text (str): The text of a heading, without marks or anchors.

        Returns:
            int: The number of characters of the icon.

        Notes:
            - Runs for every heading: its outcome is logged by the check that reads the page.
        """
        end = 0
        while end < len(text) and (
            unicodedata.category(text[end]) in self.ICON_CATEGORIES or text[end] in self.ICON_JOINERS
        ):
            end += 1
        if end == 0 or text[end : end + 1] != " ":
            return 0
        return end

    ############################
    # Publicly Exposed Methods #
    ############################

    def words(self, heading: str) -> str:
        """Return the words of a heading, without its marks, its anchor tags and its leading icons.

        Args:
            heading (str): A heading line or its text.

        Returns:
            str: The words, stripped.

        Notes:
            - Runs for every heading: its outcome is logged by the check that reads the page.
        """
        text = self._text(heading)
        return text[self._icon_length(text) :].strip()

    def icon(self, heading: str) -> str:
        """Return the leading icon of a heading, or an empty string when it has none.

        Args:
            heading (str): A heading line or its text.

        Returns:
            str: The icon.

        Notes:
            - Runs for every heading: its outcome is logged by the check that reads the page.
        """
        text = self._text(heading)
        return text[: self._icon_length(text)]

    def level(self, line: str) -> int:
        """Return the number of ``#`` marks of a heading line, or 0 for a line that is no heading.

        Args:
            line (str): A line of a page.

        Returns:
            int: The level of the heading.

        Notes:
            - Runs for every heading: its outcome is logged by the check that reads the page.
        """
        found = self.HEADING.match(line)
        return len(found.group(1)) if found else 0

    def same(self, left: str, right: str) -> bool:
        """Tell whether two headings have the same words, case included.

        Args:
            left (str): A heading line or its text.
            right (str): Another heading line or its text.

        Returns:
            bool: True when their words are equal.

        Notes:
            - Runs for every heading: its outcome is logged by the check that reads the page.
        """
        return self.words(left) == self.words(right)

    def find(self, lines: Sequence[str], level: int, words: str) -> Optional[int]:
        """Return the index of the first heading of a level with the given words.

        Args:
            lines (Sequence[str]): The lines of a page.
            level (int): The number of ``#`` marks wanted.
            words (str): The words wanted.

        Returns:
            Optional[int]: The index of the line, or None when there is none.

        Notes:
            - Runs for every heading: its outcome is logged by the check that reads the page.
        """
        for index, line in enumerate(lines):
            if self.level(line) == level and self.words(line) == words:
                return index
        return None
