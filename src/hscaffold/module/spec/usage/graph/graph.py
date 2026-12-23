from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence, Set

# First-party imports
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class CitationGraph:
    """The ID graph of a tree: each page and the IDs it cites.

    Attributes:
        tree (SpecTree): The specifications read.
        logger (Logger): The logger of the graph.
        cache (Dict[str, Dict[int, List[str]]]): The citations of each page, by relative path.
        index (Optional[Dict[str, List[SpecDocument]]]): The pages that cite each ID, once built.

    Notes:
        - The citations of a page are computed once.
        - The pages that cite an ID come from an index built at the first question, so add every page before it.
    """

    def __init__(self, tree: SpecTree, logger: Optional[Logger] = None) -> None:
        """Create the graph.

        Args:
            tree (SpecTree): The specifications read.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tree = tree
        self.cache: Dict[str, Dict[int, List[str]]] = {}
        self.index: Optional[Dict[str, List[SpecDocument]]] = None

    ############################
    # Internal Helpers Methods #
    ############################

    def _citing(self) -> Dict[str, List[SpecDocument]]:
        """Give the index of the pages that cite each ID, built once.

        Returns:
            Dict[str, List[SpecDocument]]: The citing pages of each ID, sorted by relative path.
        """
        if self.index is not None:
            return self.index
        index: Dict[str, List[SpecDocument]] = {}
        pages = sorted(self.tree.pages(), key=lambda page: page.relative)
        for page in pages:
            for spec_id in self.cited(page):
                index.setdefault(spec_id, []).append(page)
        self.index = index
        self.logger.debug("Indexed %d IDs cited by %d pages.", len(index), len(pages))
        return index

    def _has_kind(self, document: SpecDocument, codes: Sequence[str]) -> bool:
        """Tell whether a page is of one of the given kinds.

        Args:
            document (SpecDocument): The page.
            codes (Sequence[str]): The kind codes.

        Returns:
            bool: ``True`` when the page has a kind whose code is listed.

        Notes:
            - Runs for every event: ``of_kind`` and ``citers`` log the pages kept.
        """
        kind = self.tree.kind_of(document)
        return kind is not None and kind.code in codes

    ############################
    # Publicly Exposed Methods #
    ############################

    def of_kind(self, code: str) -> List[SpecDocument]:
        """List the pages of one kind.

        Args:
            code (str): The kind code, such as ``u`` or ``uc``.

        Returns:
            List[SpecDocument]: The pages of that kind, sorted by relative path.
        """
        found = [page for page in self.tree.pages() if self._has_kind(page, [code])]
        self.logger.debug("Found %d pages of one kind.", len(found))
        return sorted(found, key=lambda page: page.relative)

    def citations(self, document: SpecDocument) -> Dict[int, List[str]]:
        """List the IDs cited on each line of a page.

        Args:
            document (SpecDocument): The page.

        Returns:
            Dict[int, List[str]]: The IDs of each line, from 1, each once and in order of appearance, without the
                ID of the page. A line citing none is absent.

        Notes:
            - Code spans, fences and comments are left out.
        """
        if document.relative in self.cache:
            return self.cache[document.relative]
        own = self.tree.id_of(document)
        found: Dict[int, List[str]] = {}
        for line, spec_id in document.matches(self.tree.citation_pattern()):
            if spec_id == own:
                continue
            ids = found.setdefault(line, [])
            if spec_id not in ids:
                ids.append(spec_id)
        self.cache[document.relative] = found
        self.logger.debug("Read the citations of %d lines of a page.", len(found))
        return found

    def cited(self, document: SpecDocument) -> Set[str]:
        """List every ID a page cites.

        Args:
            document (SpecDocument): The page.

        Returns:
            Set[str]: The IDs, without the ID of the page.
        """
        return {spec_id for ids in self.citations(document).values() for spec_id in ids}

    def citers(self, spec_id: str, codes: Optional[Sequence[str]] = None) -> List[SpecDocument]:
        """List the pages that cite an ID.

        Args:
            spec_id (str): The ID in upper case.
            codes (Optional[Sequence[str]]): The kind codes to keep, every page by default.

        Returns:
            List[SpecDocument]: The citing pages, sorted by relative path. A README is never one.
        """
        found = self._citing().get(spec_id, [])
        if codes is not None:
            found = [page for page in found if self._has_kind(page, codes)]
        self.logger.debug("Found %d pages citing an ID.", len(found))
        return list(found)
