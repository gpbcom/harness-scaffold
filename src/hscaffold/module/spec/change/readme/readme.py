from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.page.navigation.navigation import SpecPageNavigation


class SpecChangeReadme:
    """The Contents table of a folder README, transformed by a change, with no file written.

    Attributes:
        WITHDRAWN (ClassVar[str]): The status icon of a withdrawn page, read from the document icon list.
        LABEL (ClassVar[str]): The pattern of the label of a link.
        ID_CELL (ClassVar[int]): The index of the ID cell of a row split on its bars.
        TITLE_CELL (ClassVar[int]): The index of the title cell of a row split on its bars.
        STATUS_CELL (ClassVar[int]): The index of the status cell of a row split on its bars.
        logger (Logger): The logger of the README operations.
    """

    WITHDRAWN: ClassVar[str] = DocumentIcons().icon("out-of-scope")
    LABEL: ClassVar[str] = r"\[[^\]]*\]"
    ID_CELL: ClassVar[int] = 2
    TITLE_CELL: ClassVar[int] = 3
    STATUS_CELL: ClassVar[int] = 4

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the README operations.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _row(self, line: str, spec_id: str) -> Optional[List[str]]:
        """Split a line into its cells when it is the row of an ID.

        Args:
            line (str): The line.
            spec_id (str): The ID.

        Returns:
            Optional[List[str]]: The line split on its bars, or ``None`` when it is not the row of the ID.
        """
        if not line.startswith("|"):
            return None
        cells = line.split("|")
        if len(cells) != SpecPageNavigation.ROW_CELLS + 2 or cells[self.ID_CELL].strip() != spec_id:
            return None
        self.logger.debug("Found the row of %s.", spec_id)
        return cells

    ############################
    # Publicly Exposed Methods #
    ############################

    def withdrawn(self, text: str, spec_id: str) -> str:
        """Mark the row of an ID as withdrawn.

        Args:
            text (str): The text of the README.
            spec_id (str): The ID of the page.

        Returns:
            str: The text with the status cell of the row of the ID set to the withdrawn icon, or unchanged when no
                row has the ID.
        """
        lines = text.split("\n")
        for index, line in enumerate(lines):
            cells = self._row(line, spec_id)
            if cells is None:
                continue
            cell = cells[self.STATUS_CELL]
            cells[self.STATUS_CELL] = (
                f"{cell[: len(cell) - len(cell.lstrip())]}{self.WITHDRAWN}{cell[len(cell.rstrip()) :]}"
            )
            lines[index] = "|".join(cells)
            self.logger.info("Withdrew the row of %s.", spec_id)
            return "\n".join(lines)
        self.logger.debug("No row for %s to withdraw.", spec_id)
        return text

    def retitled(self, text: str, spec_id: str, title: str) -> str:
        """Change the link label of the row of an ID.

        Args:
            text (str): The text of the README.
            spec_id (str): The ID of the page.
            title (str): The new label.

        Returns:
            str: The text with the link label of the row of the ID set to the title, or unchanged when no row has the
                ID.
        """
        lines = text.split("\n")
        for index, line in enumerate(lines):
            cells = self._row(line, spec_id)
            if cells is None:
                continue
            cells[self.TITLE_CELL] = re.sub(
                self.LABEL, f"[{title}]".replace("\\", "\\\\"), cells[self.TITLE_CELL], count=1
            )
            lines[index] = "|".join(cells)
            self.logger.info("Retitled the row of %s.", spec_id)
            return "\n".join(lines)
        self.logger.debug("No row for %s to retitle.", spec_id)
        return text
