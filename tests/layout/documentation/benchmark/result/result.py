from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from tests.e2e.benchmark.page.page import ResultPage


class HeadToHeadResult:
    """The result page of the head-to-head, read back (REQ-T11-10, criteria 6, 12 and 22).

    Attributes:
        MEASURED_MODE (str): The mode of a run whose scores hold.
        NOT_MEASURED (str): The text of a cell that holds no measure.
        MODE_LINE (str): The pattern of the line that states the mode, a remark after a comma allowed.
        CELL_BORDER (str): The pattern of a pipe that separates two cells, an escaped pipe left out.
        SPREAD_WIDTH (int): The number of cells of a row of the spread table.
        path (Path): The page read.
        mode (str): The mode of the run, ``stand-in`` or ``full``.
        versions (Dict[str, str]): The version of each contender, in the order of the page.
        values (Dict[str, Dict[str, str]]): The cell text of each contender, by criterion id.
        titles (Dict[str, str]): The title of each criterion, by criterion id.
        spreads (List[Tuple[str, str, str, str, str, str, str]]): The rows of the spread table, in order.
        columns (List[str]): The contender columns of the matrix, in order.
    """

    MEASURED_MODE: ClassVar[str] = "full"
    NOT_MEASURED: ClassVar[str] = "not measured"
    MODE_LINE: ClassVar[str] = r"Mode: ([a-z-]+)(?:, [^.]*)?\."
    CELL_BORDER: ClassVar[str] = r"(?<!\\)\|"
    SPREAD_WIDTH: ClassVar[int] = 7

    def __init__(self, path: Path) -> None:
        """Read and parse a result page.

        Args:
            path (Path): The result page.

        Raises:
            ValueError: If a section, the mode line or a cell of the spread table is missing.
        """
        self.path = path
        sections = self._sections(path.read_text(encoding="utf-8"))
        self.mode = self._mode(sections["## Run"])
        self.versions: Dict[str, str] = {row[0]: row[1] for row in self._table(sections["## Versions"])[1:]}
        matrix = self._table(sections["## Matrix"])
        self.columns: List[str] = matrix[0][2:-1] if matrix else []
        self.values: Dict[str, Dict[str, str]] = {
            row[0]: dict(zip(self.columns, row[2:-1], strict=False)) for row in matrix[1:]
        }
        self.titles: Dict[str, str] = {row[0]: row[1] for row in matrix[1:]}
        self.spreads = self._spreads(sections["## Spread"])

    ############################
    # Internal Helpers Methods #
    ############################

    def _sections(self, text: str) -> Dict[str, List[str]]:
        """Split a page into its sections.

        Args:
            text (str): The page.

        Returns:
            Dict[str, List[str]]: The lines of each section, by heading.

        Raises:
            ValueError: If a heading of the page is missing.
        """
        sections: Dict[str, List[str]] = {}
        heading = ""
        for line in text.splitlines():
            if line.startswith("## "):
                heading = line.strip()
                sections[heading] = []
            elif heading:
                sections[heading].append(line.strip())
        missing = [name for name in ResultPage.SECTIONS if name not in sections]
        if missing:
            raise ValueError(f"The result page {self.path} lacks the sections {', '.join(missing)}.")
        return sections

    def _mode(self, lines: List[str]) -> str:
        """Read the mode of the run.

        Args:
            lines (List[str]): The lines of the run section.

        Returns:
            str: The mode.

        Raises:
            ValueError: If no line states a known mode.
        """
        for line in lines:
            match = re.fullmatch(self.MODE_LINE, line)
            if match and match.group(1) in ResultPage.MODES:
                return match.group(1)
        raise ValueError(f"The result page {self.path} states no known mode.")

    def _table(self, lines: List[str]) -> List[List[str]]:
        """Read the table of a section.

        Args:
            lines (List[str]): The lines of the section.

        Returns:
            List[List[str]]: The cells of the header then of each row, the rule below the header left out.
        """
        rows = [
            [cell.strip().replace("\\|", "|") for cell in re.split(self.CELL_BORDER, line)[1:-1]]
            for line in lines
            if line.startswith("|")
        ]
        return rows[:1] + rows[2:]

    def _spreads(self, lines: List[str]) -> List[Tuple[str, str, str, str, str, str, str]]:
        """Read the rows of the spread table.

        Args:
            lines (List[str]): The lines of the spread section.

        Returns:
            List[Tuple[str, str, str, str, str, str, str]]: Contender, sample, measure, median, low, high and runs.

        Raises:
            ValueError: If a row does not have one cell for each column.
        """
        spreads: List[Tuple[str, str, str, str, str, str, str]] = []
        for row in self._table(lines)[1:]:
            if len(row) != self.SPREAD_WIDTH:
                raise ValueError(f"The result page {self.path} has a spread row of {len(row)} cells.")
            contender, sample, measure, median, low, high, runs = row
            spreads.append((contender, sample, measure, median, low, high, runs))
        return spreads

    ############################
    # Publicly Exposed Methods #
    ############################

    def pending(self) -> bool:
        """Tell whether the measured run is still to come.

        Returns:
            bool: True unless the mode is the measured one.
        """
        return self.mode != self.MEASURED_MODE

    def contenders(self) -> List[str]:
        """List the contender columns of the matrix.

        Returns:
            List[str]: The contenders, in the order of the matrix.
        """
        return list(self.columns)

    def cell(self, criterion: str, contender: str) -> Optional[str]:
        """Give the text of one cell of the matrix.

        Args:
            criterion (str): The criterion id.
            contender (str): The contender.

        Returns:
            Optional[str]: The text, or None when the row or the column is absent.
        """
        return self.values.get(criterion, {}).get(contender)
