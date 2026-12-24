from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.module.spec.contradiction.candidate.candidate import ContradictionCandidate
from hscaffold.model.module.spec.contradiction.citation.citation import LineCitation
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus
from hscaffold.model.module.spec.contradiction.statement.statement import ContradictionStatement
from hscaffold.module.spec.contradiction.value.value import StatementValues
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class CitingPairs:
    """Find the pairs of pages and of lines that cite the same IDs.

    Attributes:
        SHARED_IDS_MIN (ClassVar[int]): The fewest IDs two pages or two lines must share.
        tree (SpecTree): The specifications read.
        values (StatementValues): The reader of the values of a line.
        logger (Logger): The logger of the finder.
        cache (Dict[str, List[LineCitation]]): The citations of each page, by relative path.

    Notes:
        - The pages are paired through an index of ID to pages, never by comparing every pair of the corpus.
        - The citations of a page are computed once.
        - **Read only: nothing is written, and the text of a line is never logged.**
    """

    SHARED_IDS_MIN: ClassVar[int] = 2

    def __init__(
        self, tree: SpecTree, values: Optional[StatementValues] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the finder.

        Args:
            tree (SpecTree): The specifications read.
            values (Optional[StatementValues]): The reader of values, a default one when absent.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tree = tree
        self.values = values if values else StatementValues()
        self.cache: Dict[str, List[LineCitation]] = {}

    ############################
    # Internal Helpers Methods #
    ############################

    def _candidate(
        self,
        first: SpecDocument,
        second: SpecDocument,
        shared: List[str],
        pair_lines: Tuple[LineCitation, LineCitation],
    ) -> Optional[ContradictionCandidate]:
        """Build the candidate of two lines when their values differ.

        Args:
            first (SpecDocument): The first page.
            second (SpecDocument): The second page.
            shared (List[str]): The IDs the pages share.
            pair_lines (Tuple[LineCitation, LineCitation]): The cited line of each of the two pages.

        Returns:
            Optional[ContradictionCandidate]: The candidate, or ``None`` when the lines do not qualify.
        """
        cited_a, cited_b = pair_lines
        line_a, line_b = cited_a.line, cited_b.line
        ids_a, ids_b = cited_a.spec_ids, cited_b.spec_ids
        common = sorted(set(ids_a) & set(ids_b) & set(shared))
        if len(common) < self.SHARED_IDS_MIN:
            self.logger.debug("Left out two lines sharing %d IDs.", len(common))
            return None
        values_a = self.values.of_line(first.lines[line_a - 1])
        values_b = self.values.of_line(second.lines[line_b - 1])
        if not self.values.differences(values_a, values_b):
            self.logger.debug("Left out two lines with the same values.")
            return None
        self.logger.debug("Kept two lines sharing %d IDs with different values.", len(common))
        return ContradictionCandidate(
            first=ContradictionStatement(
                page=first.relative,
                line=line_a,
                text=first.lines[line_a - 1].strip(),
                ids=ids_a,
                values=values_a,
            ),
            second=ContradictionStatement(
                page=second.relative,
                line=line_b,
                text=second.lines[line_b - 1].strip(),
                ids=ids_b,
                values=values_b,
            ),
            shared_ids=common,
            status=ContradictionStatus.POSSIBLE,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def citations(self, document: SpecDocument) -> List[LineCitation]:
        """List the IDs cited on each line of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            List[LineCitation]: The sorted, unique IDs of each line, sorted by line. A line citing none is absent.

        Notes:
            - Code spans, fences and comments are left out.
        """
        if document.relative in self.cache:
            return self.cache[document.relative]
        found: Dict[int, Set[str]] = {}
        for line, text in document.matches(self.tree.citation_pattern()):
            found.setdefault(line, set()).add(text)
        result = [LineCitation(line=line, spec_ids=sorted(ids)) for line, ids in sorted(found.items())]
        self.cache[document.relative] = result
        self.logger.debug("Read the citations of %d lines of a page.", len(result))
        return result

    def pairs(self, documents: Sequence[SpecDocument]) -> List[Tuple[SpecDocument, SpecDocument, List[str]]]:
        """Pair the pages that cite at least ``SHARED_IDS_MIN`` same IDs.

        Args:
            documents (Sequence[SpecDocument]): The pages.

        Returns:
            List[Tuple[SpecDocument, SpecDocument, List[str]]]: The two pages, the one whose relative path sorts
                first being the first, and the sorted IDs they share, sorted by the two relative paths.
        """
        ordered = sorted(documents, key=lambda document: document.relative)
        index: Dict[str, List[SpecDocument]] = {}
        for document in ordered:
            cited = {identifier for item in self.citations(document) for identifier in item.spec_ids}
            for identifier in sorted(cited):
                index.setdefault(identifier, []).append(document)
        shared: Dict[Tuple[str, str], List[str]] = {}
        by_path: Dict[str, SpecDocument] = {document.relative: document for document in ordered}
        for identifier, pages in index.items():
            for position, first in enumerate(pages):
                for second in pages[position + 1 :]:
                    if first.relative == second.relative:
                        continue
                    shared.setdefault((first.relative, second.relative), []).append(identifier)
        found = [
            (by_path[first], by_path[second], sorted(ids))
            for (first, second), ids in sorted(shared.items())
            if len(ids) >= self.SHARED_IDS_MIN
        ]
        self.logger.debug("Paired %d of %d pages.", len(found), len(ordered))
        return found

    def candidates(self, documents: Sequence[SpecDocument]) -> List[ContradictionCandidate]:
        """Find the pairs of lines that cite the same IDs and hold different values.

        Args:
            documents (Sequence[SpecDocument]): The pages.

        Returns:
            List[ContradictionCandidate]: The candidates, sorted by first page, first line, second page and second
                line.
        """
        found: List[ContradictionCandidate] = []
        for first, second, shared in self.pairs(documents):
            for cited_a in self.citations(first):
                for cited_b in self.citations(second):
                    candidate = self._candidate(first, second, shared, (cited_a, cited_b))
                    if candidate is not None:
                        found.append(candidate)
        found.sort(key=lambda item: (item.first.page, item.first.line, item.second.page, item.second.line))
        self.logger.debug("Found %d candidates among %d pages.", len(found), len(documents))
        return found
