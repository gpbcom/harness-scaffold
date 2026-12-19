from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.model.module.spec.impact.citation.citation import SpecCitation
from hscaffold.model.module.spec.impact.enums import SpecCitationKind
from hscaffold.module.spec.impact.search.search import IdSearch
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class PageCitations:
    """The specification pages that cite the asked IDs.

    Attributes:
        RULE (ClassVar[str]): The line that comes before a footer.
        root (Path): The project root, against which the paths are made relative.
        search (IdSearch): The search of the asked IDs.
        logger (Logger): The logger of the reader.

    Notes:
        - Every allocated ID is written in its own page, in the Contents of its folder README, in breadcrumbs and in
          footers. **None of these is a citation**, else "Nothing cites" could never be printed.
        - The ID a page holds, its breadcrumb line, its footer line (the last one after a ``---`` line) and the lines
          of the Contents of a README are left out, as are code fences, inline code and HTML comments.
    """

    RULE: ClassVar[str] = "---"

    def __init__(self, root: Path, search: IdSearch, logger: Optional[Logger] = None) -> None:
        """Create the reader of the citations of some IDs.

        Args:
            root (Path): The project root.
            search (IdSearch): The search of the asked IDs.
            logger (Optional[Logger]): The logger to use. Defaults to the logger of the module.
        """
        self.root = root
        self.search = search
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _navigation_lines(self, document: SpecDocument) -> Set[int]:
        """List the lines of a page that are no citation: breadcrumb, footer and Contents.

        Args:
            document (SpecDocument): The page.

        Returns:
            Set[int]: The line numbers, from 1.
        """
        skipped: Set[int] = set()
        first = self._first(document)
        last = self._last(document)
        if document.breadcrumb() is not None:
            skipped.add(first)
        if last > first and self._previous(document, last) == self.RULE:
            skipped.add(last)
        if document.is_readme:
            for start, heading, body in document.sections():
                if heading == SpecDocument.CONTENTS:
                    skipped.update(range(start, start + 2 + body.count("\n")))
        self.logger.debug("Left out %d navigation lines of %s.", len(skipped), document.relative)
        return skipped

    def _previous(self, document: SpecDocument, number: int) -> str:
        """Read the non-blank line before a line.

        Args:
            document (SpecDocument): The page.
            number (int): The line number from 1.

        Returns:
            str: The stripped line, or an empty string when there is none.
        """
        return next((line.strip() for line in reversed(document.lines[: number - 1]) if line.strip()), "")

    def _first(self, document: SpecDocument) -> int:
        """Find the first non-blank line of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            int: The line number from 1, or 0 when the page is blank.
        """
        return next((number for number, line in enumerate(document.lines, start=1) if line.strip()), 0)

    def _last(self, document: SpecDocument) -> int:
        """Find the last non-blank line of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            int: The line number from 1, or 0 when the page is blank.
        """
        return next((number for number, line in reversed(list(enumerate(document.lines, start=1))) if line.strip()), 0)

    ############################
    # Publicly Exposed Methods #
    ############################

    def of_tree(self, tree: SpecTree) -> List[SpecCitation]:
        """List the lines of the pages that cite an asked ID.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[SpecCitation]: One citation per line, in the order of the documents then of the lines.
        """
        citations: List[SpecCitation] = []
        for document in tree.documents:
            own = tree.id_of(document)
            skipped = self._navigation_lines(document)
            found = [
                (line, spec_id)
                for line, spec_id in document.matches(self.search.pattern)
                if line not in skipped and spec_id != own
            ]
            relative = document.path.resolve().relative_to(self.root.resolve()).as_posix()
            for line, ids in self.search.grouped(found):
                citations.append(SpecCitation(kind=SpecCitationKind.PAGE, path=relative, line=line, ids=ids))
        self.logger.info("Found %d lines of pages that cite the asked IDs.", len(citations))
        return citations
