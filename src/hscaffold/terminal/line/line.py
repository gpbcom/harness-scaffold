from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# Third-party imports
from rich.cells import cell_len


class LineWrapper:
    """Wrap text to the width of a terminal, counting icons and wide letters as two columns.

    Attributes:
        VARIATION_SELECTOR (str): The character U+FE0F, which asks for the emoji form of the character before it.
        GLUE (str): A private-use character that stands for a space inside a kept text while the line is split.
        logger (Logger): Logger of the wrapper.
    """

    VARIATION_SELECTOR: ClassVar[str] = "️"
    GLUE: ClassVar[str] = "\ue000"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the wrapper.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _wrap_line(self, line: str, width_cols: int, indent: int, keep: Optional[str] = None) -> List[str]:
        """Wrap one source line greedily on spaces.

        Args:
            line (str): The source line, without a line break.
            width_cols (int): The width in columns.
            indent (int): The number of spaces that start the second and later lines.
            keep (Optional[str]): A text that is never broken, such as an icon and its word, ``None`` for none.

        Returns:
            List[str]: The wrapped lines, never empty.
        """
        if keep and " " in keep:
            line = line.replace(keep, keep.replace(" ", self.GLUE))
        words = line.split()
        if not words:
            self.logger.debug("Kept an empty source line.")
            return [""]
        lines: List[str] = []
        current = words[0]
        for word in words[1:]:
            if self.cell_width(current) + 1 + self.cell_width(word) <= width_cols:
                current = f"{current} {word}"
            else:
                lines.append(current)
                current = " " * indent + word
        lines.append(current)
        self.logger.debug("Wrapped one source line into %d lines.", len(lines))
        return [text.replace(self.GLUE, " ") for text in lines]

    ############################
    # Publicly Exposed Methods #
    ############################

    def cell_width(self, text: str) -> int:
        """Count the columns a text takes.

        Args:
            text (str): The text, with no ANSI escape sequence.

        Returns:
            int: The number of columns.

        Notes:
            - U+FE0F counts 0 and makes the character before it count 2.
        """
        total = 0
        previous = 0
        for character in text:
            if character == self.VARIATION_SELECTOR:
                total += 2 - previous if previous < 2 else 0
                previous = 2
                continue
            previous = cell_len(character)
            total += previous
        self.logger.debug("Counted %d columns for %d characters.", total, len(text))
        return total

    def wrap(self, text: str, width_cols: Optional[int], indent: int = 0, keep: Optional[str] = None) -> List[str]:
        """Wrap a text to a width without cutting a word.

        Args:
            text (str): The text, whose source lines are split on a line break.
            width_cols (Optional[int]): The width in columns, ``None`` for no wrapping.
            indent (int): The number of spaces that start the second and later lines of a source line.
            keep (Optional[str]): A text never broken at its spaces, such as a badge, ``None`` for none.

        Returns:
            List[str]: The lines, never empty.

        Notes:
            - A word wider than the room left goes whole on a line of its own.
            - A kept text moves whole to the next line when it does not fit.
        """
        source = text.split("\n")
        if width_cols is None:
            self.logger.debug("Kept %d source lines unwrapped.", len(source))
            return source
        lines: List[str] = []
        for line in source:
            lines.extend(self._wrap_line(line, width_cols, indent, keep))
        self.logger.debug("Wrapped %d source lines into %d lines.", len(source), len(lines))
        return lines
