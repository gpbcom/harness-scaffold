from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from re import Pattern
from re import compile as compile_pattern
from typing import ClassVar, Optional


class DocumentHeading:
    """Compare headings by their words, whatever their icons and anchors.

    Attributes:
        ANCHOR (ClassVar[Pattern[str]]): The opening or closing tag of an HTML anchor.
        logger (Logger): The logger of the class.
    """

    ANCHOR: ClassVar[Pattern[str]] = compile_pattern(r"<a(?:\s[^>]*)?>|</a>")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the comparer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def words(self, line: str) -> str:
        """Give a heading line without its anchors and icons.

        Args:
            line (str): The line, such as ``## 📑 Summary``.

        Returns:
            str: The line with its HTML anchor tags dropped, its leading ``#`` run kept and every leading token
                without a letter or a digit dropped.

        Notes:
            - A line with no leading ``#`` run is treated the same way, from its first character.
        """
        text = self.ANCHOR.sub("", line).rstrip()
        marks = len(text) - len(text.lstrip("#"))
        prefix = text[:marks]
        tokens = text[marks:].split()
        while tokens and not any(char.isalnum() for char in tokens[0]):
            tokens.pop(0)
        self.logger.debug("Read the words of a heading of %d tokens.", len(tokens))
        if not prefix:
            return " ".join(tokens)
        return prefix + " " + " ".join(tokens)

    def same(self, left: str, right: str) -> bool:
        """Tell whether two headings have the same words.

        Args:
            left (str): The first heading line.
            right (str): The second heading line.

        Returns:
            bool: ``True`` when ``words`` gives the same text for both.
        """
        return self.words(left) == self.words(right)
