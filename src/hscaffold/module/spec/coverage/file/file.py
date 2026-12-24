from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.spec.coverage.row.row import SpecCoverageRow
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem
from hscaffold.module.spec.exception import SESpecCoverageUnreadable


class SpecCoverageFile:
    """The coverage file of one owner, read and written by this class only.

    Attributes:
        SUBFOLDER (ClassVar[str]): The folder of the coverage files, below the retro-specs folder.
        SUFFIX (ClassVar[str]): The extension of a coverage file.
        TITLE (ClassVar[str]): The start of the title of a coverage file.
        SCANNED (ClassVar[str]): The start of the line that lists the scanned kinds.
        NOT_SCANNED (ClassVar[str]): The start of the line that lists the kinds no pack scans.
        NONE (ClassVar[str]): The text of an empty list of kinds.
        GAP_NAME (ClassVar[str]): The text written for the kind of a gap.
        LISTED (ClassVar[List[CodeItemKind]]): The kinds a pack may scan, in the order they are listed.
        HEADER (ClassVar[List[str]]): The two lines of the head of the table.
        CELL_SPLIT (ClassVar[str]): The pattern of a cell separator, a pipe that is not escaped.
        EVIDENCE (ClassVar[str]): The pattern of the Evidence cell.
        path (Path): The coverage file.
        relative (str): The same path from the root, with ``/``.
        owner (str): The owner of the file.
        depth (int): The number of folders between the coverage file and the root.
        files (TextFile): The reader and writer of the text.
        logger (Logger): The logger of the file.
    """

    SUBFOLDER: ClassVar[str] = "coverage"
    SUFFIX: ClassVar[str] = ".md"
    TITLE: ClassVar[str] = "# Coverage of "
    SCANNED: ClassVar[str] = "**Scanned:** "
    NOT_SCANNED: ClassVar[str] = "**Not scanned:** "
    NONE: ClassVar[str] = "none"
    GAP_NAME: ClassVar[str] = "unreadable"
    LISTED: ClassVar[List[CodeItemKind]] = [
        CodeItemKind.ROUTE,
        CodeItemKind.JOB,
        CodeItemKind.EVENT,
        CodeItemKind.STATE,
        CodeItemKind.SCREEN,
    ]
    HEADER: ClassVar[List[str]] = ["| Kind | Item | Evidence | Covered by |", "| --- | --- | --- | --- |"]
    CELL_SPLIT: ClassVar[str] = r"(?<!\\)\|"
    EVIDENCE: ClassVar[str] = r"^\[(?P<file>.+)#L(?P<line>\d+)\]\(.+#L\d+\)$"

    def __init__(self, root: Path, folder: str, owner: str, logger: Optional[Logger] = None) -> None:
        """Create the coverage file of one owner, without reading it.

        Args:
            root (Path): The root of the project.
            folder (str): The retro-specs folder, relative to the root.
            owner (str): The owner of the file.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.owner = owner
        self.files = TextFile()
        self.path = root / folder / self.SUBFOLDER / f"{owner}{self.SUFFIX}"
        self.relative = self.path.relative_to(root).as_posix()
        self.depth = len(self.path.relative_to(root).parts) - 1

    ############################
    # Internal Helpers Methods #
    ############################

    def _unreadable(self, why: str) -> SESpecCoverageUnreadable:
        """Build the exception of a file that cannot be read.

        Args:
            why (str): The reason, in one sentence.

        Returns:
            SESpecCoverageUnreadable: The exception to raise.
        """
        return SESpecCoverageUnreadable(f"The coverage file {self.relative} is unreadable: {why}", "Repair it by hand.")

    def _escape(self, text: str) -> str:
        """Escape the pipes of a cell.

        Args:
            text (str): The text of the cell.

        Returns:
            str: The text with each pipe preceded by a backslash.
        """
        return text.replace("|", "\\|")

    def _kind_text(self, kind: CodeItemKind) -> str:
        """Give the text written for a kind.

        Args:
            kind (CodeItemKind): The kind.

        Returns:
            str: ``unreadable`` for a gap, the value of the kind otherwise.
        """
        return self.GAP_NAME if kind is CodeItemKind.GAP else kind.value

    def _row_text(self, item: SpecInventoryItem) -> str:
        """Write the row of an item.

        Args:
            item (SpecInventoryItem): The item.

        Returns:
            str: The row, with an empty Covered by cell and no line end.
        """
        self.logger.debug("Writing the row of %s.", item.name)
        link = f"{'../' * self.depth}{item.file}#L{item.line}"
        evidence = self._escape(f"[{item.file}#L{item.line}]({link})")
        return f"| {self._kind_text(item.kind)} | {self._escape(item.name)} | {evidence} |  |"

    def _list_text(self, kinds: List[CodeItemKind]) -> str:
        """Join kinds for a Scanned line.

        Args:
            kinds (List[CodeItemKind]): The kinds.

        Returns:
            str: The kinds joined by a comma and a space, or ``none``.
        """
        return ", ".join(kind.value for kind in kinds) if kinds else self.NONE

    def _scanned_lines(self, scanned: List[CodeItemKind]) -> Tuple[str, str]:
        """Write the two Scanned lines.

        Args:
            scanned (List[CodeItemKind]): The kinds a pack scans.

        Returns:
            Tuple[str, str]: The Scanned line and the Not scanned line.
        """
        self.logger.debug("Listing %d scanned kinds.", len(scanned))
        missing = [kind for kind in self.LISTED if kind not in scanned]
        return f"{self.SCANNED}{self._list_text(scanned)}", f"{self.NOT_SCANNED}{self._list_text(missing)}"

    def _cells(self, line: str) -> List[str]:
        """Split a table row into its cells, unescaping the pipes.

        Args:
            line (str): The row.

        Returns:
            List[str]: The stripped cells, with no leading and trailing pipe.
        """
        self.logger.debug("Splitting a row of %d characters.", len(line))
        inner = line.strip()
        inner = inner[1:] if inner.startswith("|") else inner
        inner = inner[:-1] if inner.endswith("|") and not inner.endswith("\\|") else inner
        return [cell.strip().replace("\\|", "|") for cell in re.split(self.CELL_SPLIT, inner)]

    def _kind_of(self, text: str) -> CodeItemKind:
        """Read the kind of a row.

        Args:
            text (str): The Kind cell.

        Returns:
            CodeItemKind: The kind, a gap for ``unreadable``.

        Raises:
            SESpecCoverageUnreadable: If the text names no kind.
        """
        self.logger.debug("Reading the kind %s.", text)
        if text == self.GAP_NAME:
            return CodeItemKind.GAP
        try:
            return CodeItemKind(text)
        except ValueError as error:
            self.logger.error("The coverage file %s is unreadable.", self.relative)
            raise self._unreadable(f"{text!r} is no kind.") from error

    def _parse(self, text: str) -> List[SpecCoverageRow]:
        """Parse the table of a coverage text.

        Args:
            text (str): The normalised text.

        Returns:
            List[SpecCoverageRow]: The rows, in order.

        Raises:
            SESpecCoverageUnreadable: If the table is missing or a row is damaged.
        """
        lines = text.split("\n")
        start = next((index for index, line in enumerate(lines) if line.strip() == self.HEADER[0]), None)
        if start is None or start + 1 >= len(lines) or lines[start + 1].strip() != self.HEADER[1]:
            self.logger.error("The coverage file %s is unreadable.", self.relative)
            raise self._unreadable("it holds no table.")
        rows: List[SpecCoverageRow] = []
        for index in range(start + 2, len(lines)):
            if not lines[index].strip().startswith("|"):
                break
            cells = self._cells(lines[index])
            evidence = re.match(self.EVIDENCE, cells[2]) if len(cells) == 4 else None
            if evidence is None:
                self.logger.error("The coverage file %s is unreadable.", self.relative)
                raise self._unreadable(f"line {index + 1} is no row.")
            try:
                rows.append(
                    SpecCoverageRow(
                        kind=self._kind_of(cells[0]),
                        item=cells[1],
                        file=evidence.group("file"),
                        evidence_line=int(evidence.group("line")),
                        covered_by=cells[3],
                        row_line=index + 1,
                    )
                )
            except ValueError as error:
                self.logger.error("The coverage file %s is unreadable.", self.relative)
                raise self._unreadable(f"line {index + 1} is no row.") from error
        self.logger.debug("Parsed %d rows of %s.", len(rows), self.relative)
        return rows

    def _read(self) -> str:
        """Read the file.

        Returns:
            str: The normalised text.

        Raises:
            SESpecCoverageUnreadable: If the file is not UTF-8 or cannot be read.
        """
        try:
            return self.files.read(self.path)
        except SETextFileUnreadable as error:
            self.logger.error("The coverage file %s is unreadable.", self.relative)
            raise self._unreadable("it cannot be read as UTF-8 text.") from error

    def _refreshed(self, text: str, scanned: List[CodeItemKind]) -> str:
        """Replace the two Scanned lines of a text.

        Args:
            text (str): The text of the file.
            scanned (List[CodeItemKind]): The kinds a pack scans.

        Returns:
            str: The text with its Scanned lines rewritten, the other lines as they were.
        """
        first, second = self._scanned_lines(scanned)
        self.logger.debug("Refreshing the Scanned lines of %s.", self.relative)
        lines = text.split("\n")
        done: Set[str] = set()
        for index, line in enumerate(lines):
            if line.startswith(self.SCANNED) and self.SCANNED not in done:
                lines[index] = first
                done.add(self.SCANNED)
            elif line.startswith(self.NOT_SCANNED) and self.NOT_SCANNED not in done:
                lines[index] = second
                done.add(self.NOT_SCANNED)
        return "\n".join(lines)

    ############################
    # Publicly Exposed Methods #
    ############################

    def exists(self) -> bool:
        """Tell whether the file was written.

        Returns:
            bool: ``True`` when the file exists.
        """
        return self.path.is_file()

    def rows(self) -> List[SpecCoverageRow]:
        """Read the rows of the table.

        Returns:
            List[SpecCoverageRow]: The rows in order, none when the file does not exist.

        Raises:
            SESpecCoverageUnreadable: If the file is not UTF-8 or its table cannot be parsed.
        """
        if not self.exists():
            self.logger.debug("%s does not exist.", self.relative)
            return []
        return self._parse(self._read())

    def write(self, items: List[SpecInventoryItem], scanned: List[CodeItemKind]) -> int:
        """Create the file, or add the rows it lacks and refresh its Scanned lines.

        Args:
            items (List[SpecInventoryItem]): The items the code holds.
            scanned (List[CodeItemKind]): The kinds a pack scans.

        Returns:
            int: The number of rows added.

        Raises:
            SESpecCoverageUnreadable: If the existing file is damaged, and then it is left as it is.

        Notes:
            - A cell a person filled and any text they added are never changed.
            - Nothing is written when nothing changes.
        """
        existing = self._read() if self.exists() else None
        known: Set[Tuple[str, str, str]] = set()
        if existing is not None:
            known = {(row.kind.value, row.item, row.file) for row in self._parse(existing)}
        added: Dict[Tuple[str, str, str], str] = {}
        for item in items:
            key = (item.kind.value, item.name, item.file)
            if key not in known and key not in added:
                added[key] = self._row_text(item)
        if existing is None:
            first, second = self._scanned_lines(scanned)
            head = [f"{self.TITLE}{self.owner}", "", first, "", second, "", *self.HEADER]
            text = "\n".join([*head, *added.values()]) + "\n"
        else:
            text = self._refreshed(existing, scanned)
            if added:
                text = text if text.endswith("\n") else text + "\n"
                text += "\n".join(added.values()) + "\n"
        written = self.files.replace_text(self.path, text)
        self.logger.info("Added %d rows to %s (written: %s).", len(added), self.relative, written)
        return len(added)

    def cover(self, kind: CodeItemKind, item: str, page_id: str) -> bool:
        """Write a page into the empty Covered by cell of the row of an item.

        Args:
            kind (CodeItemKind): The kind of the item.
            item (str): The name of the item, as the Item cell reads.
            page_id (str): The ID of the page that covers the item.

        Returns:
            bool: ``True`` when the file was written, ``False`` when the file does not exist, has no such row, or the
                cell is not empty.

        Raises:
            SESpecCoverageUnreadable: If the file is not UTF-8, cannot be read or its table cannot be parsed.

        Notes:
            - Of several rows with the same kind and item, only the first is considered.
            - **A cell that holds anything is never overwritten**, and every other byte of the file is kept, its line
              ends and its byte order mark included.
        """
        row = next((found for found in self.rows() if found.kind is kind and found.item == item), None)
        if row is None or row.covered_by:
            self.logger.debug("No empty cell of %s in %s.", item, self.relative)
            return False
        try:
            lines = self.path.read_bytes().splitlines(keepends=True)
        except OSError as error:
            self.logger.error("The coverage file %s is unreadable.", self.relative)
            raise self._unreadable("it cannot be read.") from error
        line = lines[row.row_line - 1]
        body = line.rstrip(b"\r\n")
        parts = re.split(self.CELL_SPLIT, body.decode(self.files.ENCODING))
        parts[-2] = f" {self._escape(page_id)} "
        lines[row.row_line - 1] = "|".join(parts).encode(self.files.ENCODING) + line[len(body) :]
        written = self.files.replace(self.path, b"".join(lines))
        self.logger.info("Covered %s by %s in %s.", item, page_id, self.relative)
        return written
