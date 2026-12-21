from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence


class KeyLines:
    """Find the line of a key in a TOML or INI file, under the table or section that holds it.

    Attributes:
        HEADER (ClassVar[re.Pattern[str]]): The pattern of a table or section header.
        KEY (ClassVar[re.Pattern[str]]): The pattern of the start of a key line, with the key as its first group.
        lines (Sequence[str]): The lines of the file, with no line end.
        logger (Logger): The logger of the finder.
    """

    HEADER: ClassVar[re.Pattern[str]] = re.compile(r"^\s*\[+\s*([^\]]*?)\s*\]+")
    KEY: ClassVar[re.Pattern[str]] = re.compile(r"^\s*(\"[^\"]*\"|'[^']*'|[^\s=:#;\[][^=:]*?)\s*[=:]")

    def __init__(self, lines: Sequence[str], logger: Optional[Logger] = None) -> None:
        """Create one finder.

        Args:
            lines (Sequence[str]): The lines of the file, with no line end.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.lines = lines
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _plain(self, name: str) -> str:
        """Remove the quotes and the blanks of a dotted name, so that written variants compare equal.

        Args:
            name (str): A section or key name as written.

        Returns:
            str: The name with no quote and no blank.
        """
        return re.sub(r"[\"'\s]", "", name)

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, section: str, key: str) -> Optional[int]:
        """Find the line of a key, bare, quoted or dotted, under one table or section.

        Args:
            section (str): The table or section, ``""`` for the top level.
            key (str): The key.

        Returns:
            Optional[int]: The 1-based line of the first such key, or ``None`` when it is not found.
        """
        wanted_section = self._plain(section)
        wanted_key = self._plain(key)
        current = ""
        for number, text in enumerate(self.lines, start=1):
            header = self.HEADER.match(text)
            if header:
                current = self._plain(header.group(1))
                continue
            match = self.KEY.match(text)
            if match and current == wanted_section and self._plain(match.group(1)) == wanted_key:
                self.logger.debug("Found the key %s of %r at line %d.", key, section, number)
                return number
        self.logger.debug("The key %s of %r is not found.", key, section)
        return None

    def line_of(self, section: str, key: str) -> int:
        """Give the line of a key, bare, quoted or dotted, under one table or section.

        Args:
            section (str): The table or section, ``""`` for the top level.
            key (str): The key.

        Returns:
            int: The 1-based line of the first such key, ``1`` when it is not found.
        """
        line = self.find(section, key)
        self.logger.debug("Line of %s of %r is %s.", key, section, line or "unknown, using 1")
        return 1 if line is None else line
