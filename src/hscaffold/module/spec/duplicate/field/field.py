from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.module.spec.tree.document.document import SpecDocument


class EntityFields:
    """The field names of an entity page.

    Attributes:
        HEADING (ClassVar[str]): The heading of the section of the fields, lower-cased and without its icons.
        WORD (ClassVar[str]): The pattern of a character that makes a word of a heading more than an icon.
        SEPARATOR_ROW (ClassVar[str]): The pattern of the separator row of a table.
        TRIMMED (ClassVar[str]): The characters stripped from both ends of a field name.
        logger (Logger): The logger of the reader.
    """

    HEADING: ClassVar[str] = "fields"
    WORD: ClassVar[str] = r"\w"
    SEPARATOR_ROW: ClassVar[str] = r"^\|?[\s:|-]*-[\s:|-]*$"
    TRIMMED: ClassVar[str] = "` \t"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader of field names.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _title(self, heading: str) -> str:
        """Give the text of a heading, lower-cased and with its icons left out.

        Args:
            heading (str): The heading as written, with its hashes.

        Returns:
            str: The words that hold a letter or a digit.

        Notes:
            - Runs for every event: ``names`` logs the names read.
        """
        words = heading.lstrip("#").split()
        return " ".join(word for word in words if re.search(self.WORD, word)).lower()

    def _section(self, document: SpecDocument) -> List[str]:
        """Give the lines of the section of the fields, fences and comments blanked.

        Args:
            document (SpecDocument): The page.

        Returns:
            List[str]: The lines of the body, empty when the page has no such section.
        """
        for line, heading, body in document.sections():
            if self._title(heading) == self.HEADING:
                return document.structural_lines[line : line + len(body.split("\n"))]
        self.logger.debug("A page has no section of fields.")
        return []

    def _rows(self, lines: List[str]) -> List[str]:
        """Give the rows of the first table of some lines, without its header and separator rows.

        Args:
            lines (List[str]): The lines.

        Returns:
            List[str]: The stripped rows, empty when there is no table.
        """
        stripped = [line.strip() for line in lines]
        for index, line in enumerate(stripped[:-1]):
            if not line.startswith("|") or not re.match(self.SEPARATOR_ROW, stripped[index + 1]):
                continue
            rows: List[str] = []
            for row in stripped[index + 2 :]:
                if not row.startswith("|"):
                    break
                rows.append(row)
            self.logger.debug("Read a table of %d rows.", len(rows))
            return rows
        self.logger.debug("Found no table in %d lines.", len(lines))
        return []

    ############################
    # Publicly Exposed Methods #
    ############################

    def names(self, document: SpecDocument) -> List[str]:
        """Read the field names in the first column of the first table of the section of the fields.

        Args:
            document (SpecDocument): The entity page.

        Returns:
            List[str]: The names, lower-cased, without their backticks, each once and in table order.
        """
        cells = [row.removeprefix("|").split("|", 1)[0] for row in self._rows(self._section(document))]
        names = [cell.strip(self.TRIMMED).lower() for cell in cells]
        found = list(dict.fromkeys(name for name in names if name))
        self.logger.debug("Read %d field names.", len(found))
        return found
