from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple


class SpecPage:
    """One page of the specifications, with the names it writes and the ones it marks as not built.

    Notes:
        - A fenced block is an example: a screen, a transcript or a diagram. Its paths are a user's project's, so only
          its commands are read.
        - A table column headed ``Example`` holds values of a user's project too, so it is never read.
        - A ``**Built:**`` line is the page's own mark, in the words of the status board: ``⬜ not yet`` alone leaves
          the whole page out, and ``⬜ not yet:`` followed by names leaves those names out.
        - The roadmap row of a ticket that is not done, one with no ``EXPLAIN.md`` in ``docs/tickets/``, states what is
          still to be built, and so does the row of an epic that holds such a ticket.
    """

    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    FOLDER: ClassVar[Path] = ROOT / "docs" / "specs"
    BUILT: ClassVar[str] = "**Built:**"
    NOT_YET: ClassVar[str] = "⬜ not yet"
    EXAMPLE: ClassVar[str] = "Example"
    CODE: ClassVar[re.Pattern[str]] = re.compile(r"`([^`\n]+)`")
    TICKET_ROW: ClassVar[re.Pattern[str]] = re.compile(r"^\| (T\d+\.\d{2}) ")
    EPIC_ROW: ClassVar[re.Pattern[str]] = re.compile(r"^\| E\d+\.\d+ \|")
    TICKET_RANGE: ClassVar[re.Pattern[str]] = re.compile(r"T(\d+)\.(\d{2})(?: to T\1\.(\d{2}))?")

    def __init__(self, path: Path, root: Path = ROOT) -> None:
        self.path = path
        self.root = root
        self.lines = path.read_text(encoding="utf-8").splitlines()

    def _cells(self, line: str) -> List[str]:
        return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]

    def _example_column(self, number: int) -> Optional[int]:
        first = number
        while first > 0 and self.lines[first - 1].startswith("|"):
            first -= 1
        header = self._cells(self.lines[first])
        return header.index(self.EXAMPLE) if self.EXAMPLE in header else None

    def _done(self, ticket: str) -> bool:
        return (self.root / "docs" / "tickets" / ticket / "EXPLAIN.md").is_file()

    def _epic_tickets(self, line: str) -> List[str]:
        return [
            f"T{phase}.{number:02d}"
            for phase, first, last in self.TICKET_RANGE.findall(line)
            for number in range(int(first), int(last or first) + 1)
        ]

    def _open_row(self, line: str) -> bool:
        row = self.TICKET_ROW.match(line)
        if row is not None:
            return not self._done(row.group(1))
        return self.EPIC_ROW.match(line) is not None and not all(map(self._done, self._epic_tickets(line)))

    def _judged(self, number: int, line: str) -> str:
        if line.startswith(self.BUILT) or self._open_row(line):
            return ""
        if not line.startswith("|"):
            return line
        column = self._example_column(number)
        if column is None:
            return line
        return " | ".join(cell for index, cell in enumerate(self._cells(line)) if index != column)

    def built_marks(self) -> List[str]:
        return [line for line in self.lines if line.startswith(self.BUILT)]

    def wholly_unbuilt(self) -> bool:
        return any(self.NOT_YET in line and f"{self.NOT_YET}:" not in line for line in self.built_marks())

    def unbuilt_names(self) -> List[str]:
        return [
            name
            for line in self.built_marks()
            if f"{self.NOT_YET}:" in line
            for name in self.CODE.findall(line.split(f"{self.NOT_YET}:", 1)[1])
        ]

    def spans(self) -> List[Tuple[int, str]]:
        found: List[Tuple[int, str]] = []
        fenced = False
        for number, line in enumerate(self.lines):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif not fenced:
                found.extend((number + 1, name) for name in self.CODE.findall(self._judged(number, line)))
        return found

    def example_lines(self) -> List[Tuple[int, str]]:
        found: List[Tuple[int, str]] = []
        fenced = False
        for number, line in enumerate(self.lines, start=1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif fenced:
                found.append((number, line))
        return found
