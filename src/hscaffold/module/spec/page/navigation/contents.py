from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.module.spec.exception import SESpecContentsUnparsable


class SpecFolderContents:
    """The Contents table of a folder README.

    Attributes:
        HEADING (ClassVar[str]): The heading of the section.
        TABLE_HEADER (ClassVar[str]): The header line of the table.
        TABLE_RULE (ClassVar[str]): The rule line of the table.
        STATUS (ClassVar[str]): The status of a new row.
        CELLS (ClassVar[int]): The number of cells of a row.
        logger (Logger): The logger of the Contents.
    """

    HEADING: ClassVar[str] = "## Contents"
    TABLE_HEADER: ClassVar[str] = "| | ID | Page | Status |"
    TABLE_RULE: ClassVar[str] = "|---|---|---|---|"
    STATUS: ClassVar[str] = "⬜"
    CELLS: ClassVar[int] = 4

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the Contents.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _section(self, lines: List[str], readme: Path) -> Tuple[int, int]:
        """Find the lines of the Contents section.

        Args:
            lines (List[str]): The lines of the README, with their endings.
            readme (Path): The README, for messages.

        Returns:
            Tuple[int, int]: The index of the heading and the index after the section.

        Raises:
            SESpecContentsUnparsable: When there is no Contents heading.
        """
        for start, line in enumerate(lines):
            if line.strip() == self.HEADING:
                end = len(lines)
                for index in range(start + 1, len(lines)):
                    if lines[index].startswith("## ") or lines[index].strip() == "---":
                        end = index
                        break
                return start, end
        self.logger.error("The README %s has no Contents heading.", readme)
        raise SESpecContentsUnparsable(
            f"The README {readme}:1 has no '{self.HEADING}' heading.",
            f"Add a '{self.HEADING}' section with its table.",
        )

    def _table(self, lines: List[str], start: int, end: int, readme: Path) -> Tuple[int, int]:
        """Find the table of the section and check its cells.

        Args:
            lines (List[str]): The lines of the README.
            start (int): The index of the heading.
            end (int): The index after the section.
            readme (Path): The README, for messages.

        Returns:
            Tuple[int, int]: The index of the first table line and the index after the last, equal when no table.

        Raises:
            SESpecContentsUnparsable: When a line of the table does not have ``CELLS`` cells.
        """
        first = next((index for index in range(start + 1, end) if lines[index].startswith("|")), -1)
        if first < 0:
            return end, end
        last = first
        while last < end and lines[last].startswith("|"):
            cells = len(lines[last].strip().strip("|").split("|"))
            if cells != self.CELLS:
                self.logger.error("A row of %s line %d has %d cells.", readme, last + 1, cells)
                raise SESpecContentsUnparsable(
                    f"The row at {readme}:{last + 1} has {cells} cells.",
                    f"Give the row {self.CELLS} cells.",
                )
            last += 1
        return first, last

    ############################
    # Publicly Exposed Methods #
    ############################

    def ids(self, text: str, readme: Path) -> List[str]:
        """List the IDs of the rows of the table.

        Args:
            text (str): The README text.
            readme (Path): The README, for messages.

        Returns:
            List[str]: The second cell of each row, in order.

        Raises:
            SESpecContentsUnparsable: When there is no Contents heading or a row has the wrong cells.
        """
        lines = text.splitlines(keepends=True)
        start, end = self._section(lines, readme)
        first, last = self._table(lines, start, end, readme)
        found = [lines[index].strip().strip("|").split("|")[1].strip() for index in range(first + 2, last)]
        self.logger.debug("Found %d rows in %s.", len(found), readme)
        return found

    def added(self, text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str:
        """Add the row of a new page to the table.

        Args:
            text (str): The README text.
            readme (Path): The README, for messages.
            icon (str): The icon of the page.
            spec_id (SpecId): The ID of the page.
            title (str): The title of the page.
            link (str): The link of the page, relative to the README.

        Returns:
            str: The README text with the new row after the last row of the table.

        Raises:
            SESpecContentsUnparsable: When there is no Contents heading or a row has the wrong cells.
        """
        lines = text.splitlines(keepends=True)
        start, end = self._section(lines, readme)
        first, last = self._table(lines, start, end, readme)
        row = f"| {icon} | {spec_id.text} | [{title}]({link}) | {self.STATUS} |\n"
        if first < last:
            if not lines[last - 1].endswith("\n"):
                lines[last - 1] += "\n"
            lines.insert(last, row)
        else:
            tail = start
            for index in range(start + 1, end):
                if lines[index].strip():
                    tail = index
            if not lines[tail].endswith("\n"):
                lines[tail] += "\n"
            block = ["\n", f"{self.TABLE_HEADER}\n", f"{self.TABLE_RULE}\n", row]
            if tail + 1 < len(lines) and lines[tail + 1].strip():
                block.append("\n")
            lines[tail + 1 : tail + 1] = block
        self.logger.info("Added %s to the Contents of %s.", spec_id.text, readme)
        return "".join(lines)
