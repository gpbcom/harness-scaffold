from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.usage.graph.graph import CitationGraph


class OutOfScope:
    """The IDs that a capability marks out of scope.

    Attributes:
        HEADING (ClassVar[str]): The text of the heading of the section, in lower case.
        PUNCTUATION (ClassVar[str]): The pattern of the characters left out of a heading before it is compared.
        tree (SpecTree): The specifications read.
        graph (CitationGraph): The reader of the citations.
        logger (Logger): The logger of the reader.
    """

    HEADING: ClassVar[str] = "out of scope"
    PUNCTUATION: ClassVar[str] = r"[^\w\s]"

    def __init__(self, tree: SpecTree, graph: Optional[CitationGraph] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            tree (SpecTree): The specifications read.
            graph (Optional[CitationGraph]): The reader of the citations, a new one of the tree by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tree = tree
        self.graph = graph if graph else CitationGraph(tree)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_out_of_scope(self, text: str) -> bool:
        """Tell whether the text of a heading names the section.

        Args:
            text (str): The text of the heading.

        Returns:
            bool: ``True`` when the text, without case, icons and punctuation, is ``HEADING``.

        Notes:
            - Runs for every event: ``ids`` logs the sections found.
        """
        return " ".join(re.sub(self.PUNCTUATION, "", text.lower()).split()) == self.HEADING

    def _sections(self, document: SpecDocument) -> List[Tuple[int, int]]:
        """Find the sections out of scope of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            List[Tuple[int, int]]: The line of each heading and the line that ends its section, both excluded from
                the body.

        Notes:
            - Runs for every event: ``ids`` logs the sections found.
        """
        headings = document.headings()
        found: List[Tuple[int, int]] = []
        for position, (line, level, text) in enumerate(headings):
            if not self._is_out_of_scope(text):
                continue
            later = headings[position + 1 :]
            end = next((after for after, depth, _ in later if depth <= level), len(document.lines) + 1)
            found.append((line, end))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def ids(self) -> Set[str]:
        """List the IDs cited under an out-of-scope heading of a README.

        Returns:
            Set[str]: The IDs, empty when no README has such a section.
        """
        found: Set[str] = set()
        for readme in self.tree.readmes():
            for start, end in self._sections(readme):
                for cited in self.graph.citations(readme):
                    if start < cited.line < end:
                        found.update(cited.spec_ids)
        self.logger.debug("Found %d IDs out of scope.", len(found))
        return found
