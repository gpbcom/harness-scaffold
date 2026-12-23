from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.spec.data.model.field.exception import SEInvalidDataFieldException
from hscaffold.model.module.spec.data.model.field.field import DataField
from hscaffold.module.spec.tree.document.document import SpecDocument


class EntityTable:
    """The reader of the name and of the fields table of an entity page.

    Attributes:
        FIELDS_HEADING (ClassVar[str]): The text a level-2 heading ends with to hold the fields table.
        ID_PATTERN (ClassVar[str]): The pattern of an ID in a title, the text after it in group 1.
        CELL_MIN (ClassVar[int]): The fewest cells of a row that gives a field.
        EMPTY_RULE (ClassVar[str]): The text of a rule cell that states no rule.
        logger (Logger): The logger of the reader.

    Notes:
        - It reads a page and never writes it.
    """

    FIELDS_HEADING: ClassVar[str] = "Fields"
    ID_PATTERN: ClassVar[str] = r"\b[A-Z]{1,4}(?:-[A-Z]?\d+)+\s+(.+)$"
    CELL_MIN: ClassVar[int] = 2
    EMPTY_RULE: ClassVar[str] = "-"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _cells(self, line: str) -> List[str]:
        """Split a table row into its cells.

        Args:
            line (str): The row.

        Returns:
            List[str]: The stripped cells, with the backticks of each stripped.
        """
        return [cell.strip().strip("`").strip() for cell in line.strip().strip("|").split("|")]

    def _field(self, cells: List[str]) -> Optional[DataField]:
        """Build the field of a row.

        Args:
            cells (List[str]): The cells of the row.

        Returns:
            Optional[DataField]: The field, ``None`` when the row gives none.
        """
        if len(cells) < self.CELL_MIN:
            return None
        required = cells[2].lower() != "no" if len(cells) > 2 else True
        rule = cells[3] if len(cells) > 3 and cells[3] not in ("", self.EMPTY_RULE) else None
        try:
            return DataField(name=cells[0], type=cells[1], required=required, rule=rule)
        except (SEInvalidDataFieldException, ValueError):
            self.logger.debug("A row of the fields table gives no field.")
            return None

    def _rows(self, document: SpecDocument) -> List[Tuple[int, str]]:
        """Find the data rows of the first table under the fields heading.

        Args:
            document (SpecDocument): The page.

        Returns:
            List[Tuple[int, str]]: The line and the text of each row, the header and separator left out.
        """
        start = self.heading_line(document)
        if start == 1 and not self._has_heading(document):
            return []
        stop = len(document.structural_lines) + 1
        for line, _, _ in document.heading_items:
            if line > start:
                stop = line
                break
        table: List[Tuple[int, str]] = []
        for number in range(start + 1, stop):
            text = document.structural_lines[number - 1]
            if text.strip().startswith("|"):
                table.append((number, text))
            elif table:
                break
        self.logger.debug("Found %d rows under the fields heading.", len(table))
        return table[2:]

    def _has_heading(self, document: SpecDocument) -> bool:
        """Tell whether a page has a fields heading.

        Args:
            document (SpecDocument): The page.

        Returns:
            bool: ``True`` when a level-2 heading ends with ``FIELDS_HEADING``.
        """
        return any(level == 2 and text.endswith(self.FIELDS_HEADING) for _, level, text in document.heading_items)

    ############################
    # Publicly Exposed Methods #
    ############################

    def name(self, document: SpecDocument) -> str:
        """Read the name of the entity from the title of its page.

        Args:
            document (SpecDocument): The page.

        Returns:
            str: The title after its icon and its ID, the whole title without an ID, empty without a title.
        """
        title = document.title()
        if title is None:
            self.logger.debug("A page has no title.")
            return ""
        found = re.search(self.ID_PATTERN, title)
        return found.group(1).strip() if found else title.strip()

    def heading_line(self, document: SpecDocument) -> int:
        """Find the line of the fields heading.

        Args:
            document (SpecDocument): The page.

        Returns:
            int: The line, from 1, of the first level-2 heading that ends with ``FIELDS_HEADING``, else 1.
        """
        for line, level, text in document.heading_items:
            if level == 2 and text.endswith(self.FIELDS_HEADING):
                return line
        self.logger.debug("A page has no fields heading.")
        return 1

    def fields(self, document: SpecDocument) -> List[Tuple[int, DataField]]:
        """Read the fields of an entity page.

        Args:
            document (SpecDocument): The page.

        Returns:
            List[Tuple[int, DataField]]: The line and the field of each row of the first table under the fields
                heading, the rows that give no field left out.
        """
        found: List[Tuple[int, DataField]] = []
        for number, text in self._rows(document):
            field = self._field(self._cells(text))
            if field is not None:
                found.append((number, field))
        self.logger.debug("Read %d fields of a page.", len(found))
        return found
