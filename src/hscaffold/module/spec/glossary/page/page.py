from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.spec.glossary.term.exception import SEInvalidGlossaryTermException
from hscaffold.model.module.spec.glossary.term.term import GlossaryTerm
from hscaffold.module.spec.exception import SESpecPageUnreadable
from hscaffold.module.spec.glossary.exception import SEGlossaryUnreadable
from hscaffold.module.spec.glossary.variant.variant import GlossaryVariant
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class GlossaryPage:
    """The glossary page of the specifications, read as its terms and its words of ordinary English.

    Attributes:
        DEFAULT_PAGE (ClassVar[str]): The glossary page below the specifications folder.
        TERM_COLUMN (ClassVar[str]): The header of the column of the terms.
        DEFINITION_COLUMN (ClassVar[str]): The header of the column of the definitions.
        ALIAS_COLUMN (ClassVar[str]): The header of the column of the aliases.
        ALIAS_SEPARATOR (ClassVar[str]): The text that separates the aliases of a cell.
        EXCEPTIONS_HEADING (ClassVar[str]): The end of the heading of the section of ordinary words.
        SEPARATOR_ROW (ClassVar[str]): The pattern of the separator row of a table.
        LEADING (ClassVar[str]): The pattern of the characters before a term that are no letter, digit or backtick.
        BULLET_MARKERS (ClassVar[List[str]]): The starts of a list item.
        tree (SpecTree): The pages of the specifications.
        page (str): The glossary page below the specifications folder, with ``/``.
        variant (GlossaryVariant): The normaliser of the words.
        logger (Logger): The logger of the page.
    """

    DEFAULT_PAGE: ClassVar[str] = "00-vision/glossary.md"
    TERM_COLUMN: ClassVar[str] = "Term"
    DEFINITION_COLUMN: ClassVar[str] = "Definition"
    ALIAS_COLUMN: ClassVar[str] = "Also called"
    ALIAS_SEPARATOR: ClassVar[str] = ","
    EXCEPTIONS_HEADING: ClassVar[str] = "Exceptions"
    SEPARATOR_ROW: ClassVar[str] = r"^\|?[\s:|-]*-[\s:|-]*$"
    LEADING: ClassVar[str] = r"^(?:(?!`)[\W_])+"
    BULLET_MARKERS: ClassVar[List[str]] = ["- ", "* "]

    def __init__(self, tree: SpecTree, page: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of a glossary page.

        Args:
            tree (SpecTree): The pages of the specifications.
            page (Optional[str]): The page below the specifications folder, with ``/``, ``DEFAULT_PAGE`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tree = tree
        self.page = page if page else self.DEFAULT_PAGE
        self.variant = GlossaryVariant()

    ############################
    # Internal Helpers Methods #
    ############################

    def _cells(self, line: str) -> List[str]:
        """Split a table row into its stripped cells.

        Args:
            line (str): The line.

        Returns:
            List[str]: The cells, without the outer pipes.

        Notes:
            - Runs for every event: ``rows`` logs the rows it reads.
        """
        text = line.strip().removeprefix("|").removesuffix("|")
        return [cell.strip() for cell in text.split("|")]

    def _cell(self, cells: List[str], index: Optional[int]) -> str:
        """Read one cell of a row.

        Args:
            cells (List[str]): The cells.
            index (Optional[int]): The column, ``None`` when the table has none.

        Returns:
            str: The cell, empty when the column is absent or the row is shorter.
        """
        return cells[index] if index is not None and index < len(cells) else ""

    def _term(self, line: int, cells: List[str], columns: Tuple[int, int, Optional[int]]) -> GlossaryTerm:
        """Build the term of one row.

        Args:
            line (int): The line of the row.
            cells (List[str]): The cells of the row.
            columns (Tuple[int, int, Optional[int]]): The columns of the term, the definition and the aliases.

        Returns:
            GlossaryTerm: The term.

        Raises:
            SEGlossaryUnreadable: If the row is no valid term.
        """
        word = re.sub(self.LEADING, "", self._cell(cells, columns[0])).strip().strip("`").strip()
        aliases = [alias.strip() for alias in self._cell(cells, columns[2]).split(self.ALIAS_SEPARATOR)]
        try:
            return GlossaryTerm(
                term=word,
                definition=self._cell(cells, columns[1]),
                aliases=[alias for alias in aliases if alias],
                pages=[],
            )
        except SEInvalidGlossaryTermException as error:
            self.logger.error("The row of line %d of %s is no valid term: %s", line, self.page, type(error).__name__)
            raise SEGlossaryUnreadable(
                f"The glossary page {self.page} holds an invalid row at line {line}.",
                "Give the row a term and a definition, and aliases that differ from the term.",
            ) from error

    def _columns(self, header: List[str]) -> Optional[Tuple[int, int, Optional[int]]]:
        """Find the columns of a header row.

        Args:
            header (List[str]): The cells of the header row.

        Returns:
            Optional[Tuple[int, int, Optional[int]]]: The columns of the term, the definition and the aliases, or
                ``None`` when the row lacks the term or the definition column.
        """
        names = [cell.lower() for cell in header]
        if self.TERM_COLUMN.lower() not in names or self.DEFINITION_COLUMN.lower() not in names:
            self.logger.debug("A table header of %s has no term and definition columns.", self.page)
            return None
        alias = self.ALIAS_COLUMN.lower()
        return (
            names.index(self.TERM_COLUMN.lower()),
            names.index(self.DEFINITION_COLUMN.lower()),
            names.index(alias) if alias in names else None,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def exists(self) -> bool:
        """Tell whether the glossary page is a file.

        Returns:
            bool: ``True`` when the page exists below the specifications folder.
        """
        found = (self.tree.folder / self.page).is_file()
        self.logger.debug("The glossary page %s exists: %s.", self.page, found)
        return found

    def document(self) -> SpecDocument:
        """Read the glossary page.

        Returns:
            SpecDocument: The document of the tree, added when it is not yet there.

        Raises:
            SEGlossaryUnreadable: If the page does not exist or cannot be read as UTF-8 text.
        """
        path = self.tree.folder / self.page
        known = self.tree.document(path)
        if known is not None:
            return known
        if not path.is_file():
            self.logger.error("The glossary page %s does not exist.", self.page)
            raise SEGlossaryUnreadable(
                f"The glossary page {self.page} does not exist.",
                "Create the glossary page.",
            )
        try:
            return self.tree.add(path)
        except SESpecPageUnreadable as error:
            self.logger.error("The glossary page %s cannot be read: %s", self.page, type(error).__name__)
            raise SEGlossaryUnreadable(
                f"The glossary page {self.page} cannot be read as UTF-8 text.",
                "Restore the page as UTF-8 text.",
            ) from error

    def rows(self) -> List[Tuple[int, GlossaryTerm]]:
        """Read the rows of the first table of terms.

        Returns:
            List[Tuple[int, GlossaryTerm]]: The line, from 1, and the term of each row, duplicates kept.

        Raises:
            SEGlossaryUnreadable: If the page cannot be read, has no table with a term and a definition column, or
                holds a row that is no valid term.
        """
        lines = self.document().structural_lines
        for index, line in enumerate(lines):
            if not line.lstrip().startswith("|") or index + 1 >= len(lines):
                continue
            columns = self._columns(self._cells(line))
            following = lines[index + 1].strip()
            if columns is None or not following.startswith("|") or not re.match(self.SEPARATOR_ROW, following):
                continue
            found: List[Tuple[int, GlossaryTerm]] = []
            for offset in range(index + 2, len(lines)):
                if not lines[offset].lstrip().startswith("|"):
                    break
                found.append((offset + 1, self._term(offset + 1, self._cells(lines[offset]), columns)))
            self.logger.debug("Read %d glossary rows from %s.", len(found), self.page)
            return found
        self.logger.error("The glossary page %s has no table of terms.", self.page)
        raise SEGlossaryUnreadable(
            f"The glossary page {self.page} has no table with {self.TERM_COLUMN} and {self.DEFINITION_COLUMN} columns.",
            "Add the table of the glossary terms.",
        )

    def exceptions(self) -> List[str]:
        """Read the words of ordinary English the page lists.

        Returns:
            List[str]: The normal form of each list item of the section whose heading ends with ``Exceptions``,
                empty ones left out, and an empty list when there is no such section.

        Raises:
            SEGlossaryUnreadable: If the page cannot be read.
        """
        words: List[str] = []
        for _, heading, body in self.document().sections():
            if not heading.lstrip("#").strip().endswith(self.EXCEPTIONS_HEADING):
                continue
            for line in body.split("\n"):
                marker = [each for each in self.BULLET_MARKERS if line.startswith(each)]
                word = self.variant.normalised(line[len(marker[0]) :]) if marker else ""
                if word:
                    words.append(word)
        self.logger.debug("Read %d ordinary words from %s.", len(words), self.page)
        return words
