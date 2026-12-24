from __future__ import annotations

# Standard library imports
import posixpath
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair
from hscaffold.module.spec.glossary.exception import SEGlossaryUnreadable
from hscaffold.module.spec.glossary.page.page import GlossaryPage
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.usage.graph.graph import CitationGraph
from hscaffold.module.spec.usage.name.name import PageName


class DuplicateEdits:
    """The edits that the answers to a duplicate pair propose.

    Attributes:
        CELL_SEPARATOR (ClassVar[str]): The character that separates the cells of a table row.
        ANCHOR (ClassVar[str]): The character that starts the anchor of a link target.
        tree (SpecTree): The specifications read.
        graph (CitationGraph): The ID graph of the tree.
        glossary (GlossaryPage): The glossary page.
        names (PageName): The maker of the keys of names.
        logger (Logger): The logger of the class.

    Notes:
        - It only builds edits and writes nothing: they are written after the person's approval (BR-F3-08).
    """

    CELL_SEPARATOR: ClassVar[str] = "|"
    ANCHOR: ClassVar[str] = "#"

    def __init__(
        self,
        tree: SpecTree,
        graph: Optional[CitationGraph] = None,
        glossary: Optional[GlossaryPage] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the builder of edits.

        Args:
            tree (SpecTree): The specifications read.
            graph (Optional[CitationGraph]): The ID graph of the tree, a new one by default.
            glossary (Optional[GlossaryPage]): The glossary page, the default one when absent.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tree = tree
        self.graph = graph if graph else CitationGraph(tree)
        self.glossary = glossary if glossary else GlossaryPage(tree)
        self.names = PageName(tree)

    ############################
    # Internal Helpers Methods #
    ############################

    def _links(self, page: SpecDocument, masked: str, pair: DuplicatePair) -> List[Tuple[int, int, str]]:
        """Find the link targets of a line that lead to the page merged away.

        Args:
            page (SpecDocument): The citing page.
            masked (str): The line with its code and comments blanked.
            pair (DuplicatePair): The pair merged.

        Returns:
            List[Tuple[int, int, str]]: The start, the end and the new target of each link, without any anchor.
        """
        folder = posixpath.dirname(page.relative)
        kept = posixpath.relpath(pair.first, folder or ".")
        found: List[Tuple[int, int, str]] = []
        for pattern in (SpecDocument.INLINE_LINK, SpecDocument.REFERENCE):
            for link in re.finditer(pattern, masked):
                group = "angle" if link.group("angle") is not None else "bare"
                path = link.group(group).split(self.ANCHOR)[0]
                if posixpath.normpath(posixpath.join(folder, path)) == pair.second:
                    found.append((link.start(group), link.end(group), kept))
        self.logger.debug("Found %d links to the page merged away on a line.", len(found))
        return found

    def _moved(self, page: SpecDocument, line: int, masked: str, pair: DuplicatePair) -> ClarificationEdit:
        """Build the edit that moves the citations of one line to the page kept.

        Args:
            page (SpecDocument): The citing page.
            line (int): The line, from 1.
            masked (str): The line with its code and comments blanked, as long as the line.
            pair (DuplicatePair): The pair merged.

        Returns:
            ClarificationEdit: The edit of the line.
        """
        spans = self._links(page, masked, pair)
        for found in re.finditer(self.tree.citation_pattern(), masked):
            inside = any(start <= found.start() < end for start, end, _ in spans)
            if found.group(0) == pair.second_id and not inside:
                spans.append((found.start(), found.end(), pair.first_id))
        before = page.lines[line - 1]
        after = before
        for start, end, text in sorted(spans, reverse=True):
            after = after[:start] + text + after[end:]
        self.logger.debug("Moved %d citations of a line.", len(spans))
        return ClarificationEdit(page=page.relative, line=line, before=before, after=after)

    def _cell_added(self, row: str, column: int, name: str) -> Optional[str]:
        """Add a name to one cell of a table row.

        Args:
            row (str): The line of the row.
            column (int): The column of the cell, from 0.
            name (str): The name to add.

        Returns:
            Optional[str]: The new line, or ``None`` when the row has no such cell.
        """
        pieces = row.split(self.CELL_SEPARATOR)
        index = column + 1 if row.lstrip().startswith(self.CELL_SEPARATOR) else column
        if index >= len(pieces):
            self.logger.debug("A glossary row has no cell for its aliases.")
            return None
        aliases = pieces[index].strip()
        added = f"{aliases}{GlossaryPage.ALIAS_SEPARATOR} {name}" if aliases else name
        pieces[index] = f" {added} "
        self.logger.debug("Added a name to a cell of a glossary row.")
        return self.CELL_SEPARATOR.join(pieces)

    ############################
    # Publicly Exposed Methods #
    ############################

    def merge(self, pair: DuplicatePair) -> List[ClarificationEdit]:
        """Build the edits that move every citation of the page merged away to the page kept.

        Args:
            pair (DuplicatePair): The pair merged.

        Returns:
            List[ClarificationEdit]: One edit per citing line, sorted by page and line.

        Notes:
            - The page merged away is not edited and no ID is renamed, so its ID is never reused (BR-F4-02).
        """
        edits: List[ClarificationEdit] = []
        for page in self.graph.citers(pair.second_id):
            if page.relative == pair.second:
                continue
            masked = page.masked.split("\n")
            for cited in self.graph.citations(page):
                if pair.second_id in cited.spec_ids:
                    edits.append(self._moved(page, cited.line, masked[cited.line - 1], pair))
        self.logger.info("Proposed %d edits to merge %s into %s.", len(edits), pair.second_id, pair.first_id)
        return edits

    def alias(self, pair: DuplicatePair, first_name: str, second_name: str) -> Optional[ClarificationEdit]:
        """Build the glossary edit that records one name as an alias of the other.

        Args:
            pair (DuplicatePair): The pair answered.
            first_name (str): The name of the term.
            second_name (str): The name added to its aliases.

        Returns:
            Optional[ClarificationEdit]: The edit, or ``None`` when the glossary page does not exist or cannot be
                read, has no row for the term or no column of aliases, or when the name cannot be added: it is
                already a name of the row, or it holds a cell or an alias separator.
        """
        if not self.glossary.exists():
            self.logger.debug("No glossary page to record an alias of %s.", pair.first_id)
            return None
        try:
            rows = self.glossary.rows()
            document = self.glossary.document()
        except SEGlossaryUnreadable as error:
            self.logger.warning("No alias is proposed, the glossary is unreadable: %s.", type(error).__name__)
            return None
        key = self.names.key(first_name)
        match = next(((line, term) for line, term in rows if self.names.key(term.term) == key), None)
        if match is None:
            self.logger.debug("The glossary has no row for the name of %s.", pair.first_id)
            return None
        line, term = match
        header = document.structural_lines[rows[0][0] - 3].strip().strip(self.CELL_SEPARATOR)
        columns = [cell.strip().lower() for cell in header.split(self.CELL_SEPARATOR)]
        alias = GlossaryPage.ALIAS_COLUMN.lower()
        known = [each.lower() for each in [term.term, *term.aliases]]
        separators = (self.CELL_SEPARATOR, GlossaryPage.ALIAS_SEPARATOR)
        if alias not in columns or second_name.lower() in known or any(each in second_name for each in separators):
            self.logger.debug("No alias can be added to the row of %s.", pair.first_id)
            return None
        before = document.lines[line - 1]
        after = self._cell_added(before, columns.index(alias), second_name)
        if after is None:
            return None
        self.logger.info("Proposed an alias in the glossary for %s.", pair.first_id)
        return ClarificationEdit(page=self.glossary.page, line=line, before=before, after=after)
