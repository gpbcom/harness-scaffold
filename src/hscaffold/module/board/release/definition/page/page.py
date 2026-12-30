from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.config import ReleaseConfig
from hscaffold.model.module.board.release.definition.row.row import ReleaseRow
from hscaffold.module.board.release.definition.exception import SEReleaseDefinitionPageUnreadable


class ReleasePageFile:
    """The page of the roadmap that defines the releases (E-F6-05).

    Attributes:
        HEADERS (ClassVar[Tuple[str, ...]]): The header cells of the releases table.
        SEPARATOR_CELL (ClassVar[str]): The pattern of a cell of the row under the header.
        root (Path): The root of the project.
        config (HarnessConfig): The configuration of the harness.
        logger (Logger): The logger of the page.
    """

    HEADERS: ClassVar[Tuple[str, ...]] = ("Version", "Name", "Reached when", "Artefacts")
    SEPARATOR_CELL: ClassVar[str] = r":?-+:?"

    def __init__(self, root: Path, config: HarnessConfig, logger: Optional[Logger] = None) -> None:
        """Create the releases page of a project.

        Args:
            root (Path): The root of the project.
            config (HarnessConfig): The configuration of the harness.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.config = config
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _cells(self, line: str) -> List[str]:
        """Split a table line into its stripped cells.

        Args:
            line (str): A line that starts with ``|``.

        Returns:
            List[str]: The cells.
        """
        return [cell.strip() for cell in line.rstrip()[1:].removesuffix("|").split("|")]

    def _is_separator(self, line: str) -> bool:
        """Tell whether a table line is the row of dashes under a header.

        Args:
            line (str): A line that starts with ``|``.

        Returns:
            bool: Whether every cell is made of dashes and colons.
        """
        return all(re.fullmatch(self.SEPARATOR_CELL, cell) for cell in self._cells(line))

    def _lines(self) -> List[str]:
        """Read the lines of the page.

        Returns:
            List[str]: The lines, without their line ends.

        Raises:
            SEReleaseDefinitionPageUnreadable: If the page is missing, cannot be read or is not UTF-8 text.
        """
        try:
            text = self.path().read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The releases page %s cannot be read: %s.", self.relative(), type(error).__name__)
            raise SEReleaseDefinitionPageUnreadable(
                f"The releases page {self.relative()} cannot be read.",
                "Give a readable Markdown page encoded in UTF-8.",
            ) from error
        self.logger.debug("The releases page %s is read.", self.relative())
        return text.split("\n")

    def _row(self, number: int, line: str) -> ReleaseRow:
        """Read one data row of the table.

        Args:
            number (int): The 1-based line number of the row.
            line (str): The line of the row.

        Returns:
            ReleaseRow: The row, its missing cells empty and its extra cells ignored.
        """
        cells = self._cells(line)
        version, name, reached_when, artefacts = (cells + [""] * len(self.HEADERS))[: len(self.HEADERS)]
        self.logger.debug("Line %d is a release row.", number)
        return ReleaseRow(line=number, version=version, name=name, reached_when=reached_when, artefacts=artefacts)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self) -> Path:
        """Give the path of the page.

        Returns:
            Path: The page under the root of the project.
        """
        return self.root / self.relative()

    def relative(self) -> str:
        """Give the path of the page from the root.

        Returns:
            str: The configured path, or the default one, written with ``/``.
        """
        return self.config.release.definitions_file if self.config.release else ReleaseConfig.DEFINITIONS_FILE_DEFAULT

    def exists(self) -> bool:
        """Tell whether the page is a file.

        Returns:
            bool: Whether the page is a file.
        """
        return self.path().is_file()

    def rows(self) -> Optional[List[ReleaseRow]]:
        """Read the data rows of the releases table.

        Returns:
            Optional[List[ReleaseRow]]: The rows of the first table with the ``HEADERS``, ``None`` without one.

        Raises:
            SEReleaseDefinitionPageUnreadable: If the page is missing, cannot be read or is not UTF-8 text.
        """
        rows: Optional[List[ReleaseRow]] = None
        in_table = False
        header_line = 0
        for number, line in enumerate(self._lines(), start=1):
            if not line.startswith("|"):
                if rows is not None:
                    break
                in_table = False
            elif rows is not None:
                if number != header_line + 1 or not self._is_separator(line):
                    rows.append(self._row(number, line))
            elif not in_table:
                in_table = True
                if tuple(self._cells(line)) == self.HEADERS:
                    rows, header_line = [], number
        if rows is None:
            self.logger.info("The page %s holds no releases table.", self.relative())
        else:
            self.logger.info("The page %s holds %d release rows.", self.relative(), len(rows))
        return rows
