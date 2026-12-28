from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Set, Tuple

# First-party imports
from tests.e2e.parity.checklist.row import ChecklistRow


class ParityChecklist:
    """The parity checklist page, read from its Markdown table.

    Attributes:
        HEADER (ClassVar[Tuple[str, ...]]): The header cells of the checklist table.
        SOURCES (ClassVar[Tuple[str, ...]]): The sources a row may name.
        STATES (ClassVar[Tuple[str, ...]]): The states a row may be in.
        path (Path): The page read.
    """

    HEADER: ClassVar[Tuple[str, ...]] = (
        "Source",
        "Item",
        "Engine feature",
        "Test file",
        "Test",
        "State",
        "Why",
        "Decision",
    )
    SOURCES: ClassVar[Tuple[str, ...]] = ("rule", "command", "script")
    STATES: ClassVar[Tuple[str, ...]] = ("carried", "failing", "dropped")

    def __init__(self, path: Path) -> None:
        """Create the reader of the page.

        Args:
            path (Path): The page to read.
        """
        self.path = path

    ############################
    # Internal Helpers Methods #
    ############################

    def _cells(self, line: str) -> Tuple[str, ...]:
        """Split one line of a table into its cells.

        Args:
            line (str): The line.

        Returns:
            Tuple[str, ...]: The cells, without their outer whitespace and every backtick.
        """
        inner = line.strip().removeprefix("|").removesuffix("|")
        return tuple(cell.replace("`", "").strip() for cell in inner.split("|"))

    def _table(self) -> List[Tuple[int, str]]:
        """Find the rows of the checklist table.

        Returns:
            List[Tuple[int, str]]: Each row's line number and text, in page order.

        Raises:
            FileNotFoundError: If the page does not exist.
            ValueError: If no table of the page has the header.
        """
        lines = self.path.read_text(encoding="utf-8").splitlines()
        fenced = False
        for index, line in enumerate(lines):
            text = line.lstrip()
            if text.startswith("```"):
                fenced = not fenced
            elif not fenced and text.startswith("|") and self._cells(text) == self.HEADER:
                rows: List[Tuple[int, str]] = []
                for number, row in enumerate(lines[index + 2 :], start=index + 3):
                    if not row.lstrip().startswith("|"):
                        break
                    rows.append((number, row))
                return rows
        raise ValueError(
            f"No checklist table in {self.path.as_posix()}. "  # noqa: E501
            f"Its header must be {', '.join(self.HEADER)}."
        )

    def _row(self, number: int, line: str) -> ChecklistRow:
        """Read one row of the table.

        Args:
            number (int): The line number of the row.
            line (str): The line.

        Returns:
            ChecklistRow: The row.

        Raises:
            ValueError: If the row has a wrong number of cells, an unknown source or state, or an empty item.
        """
        where = f"line {number} of {self.path.as_posix()}"
        cells = self._cells(line)
        if len(cells) != len(self.HEADER):
            raise ValueError(
                f"Invalid row on {where}: {len(cells)} cells. "  # noqa: E501
                f"Must have {len(self.HEADER)}."
            )
        row = ChecklistRow(number, *cells)
        if row.source not in self.SOURCES:
            raise ValueError(
                f"Invalid row on {where}: unknown source {row.source!r}. "  # noqa: E501
                "Must be rule, command or script."
            )
        if row.state not in self.STATES:
            raise ValueError(
                f"Invalid row on {where}: unknown state {row.state!r}. "  # noqa: E501
                "Must be carried, failing or dropped."
            )
        if not row.item:
            raise ValueError(
                f"Invalid row on {where}: empty item. "  # noqa: E501
                "Must name an item of the bootstrap."
            )
        return row

    ############################
    # Publicly Exposed Methods #
    ############################

    def rows(self) -> List[ChecklistRow]:
        """Read the rows of the checklist table.

        Returns:
            List[ChecklistRow]: The rows, in page order.

        Raises:
            FileNotFoundError: If the page does not exist.
            ValueError: If no table has the header, a row is wrong or an item repeats.
        """
        rows: List[ChecklistRow] = []
        seen: Set[Tuple[str, str]] = set()
        for number, line in self._table():
            row = self._row(number, line)
            if (row.source, row.item) in seen:
                raise ValueError(
                    f"Invalid row on line {number} of {self.path.as_posix()}: {row.source} {row.item} repeats. "  # noqa: E501
                    "Must appear once."
                )
            seen.add((row.source, row.item))
            rows.append(row)
        return rows
