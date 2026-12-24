from __future__ import annotations

# Standard library imports
from itertools import combinations
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair
from hscaffold.model.module.spec.duplicate.term.term import TermAliases
from hscaffold.module.spec.duplicate.field.field import EntityFields
from hscaffold.module.spec.glossary.exception import SEGlossaryUnreadable
from hscaffold.module.spec.glossary.page.page import GlossaryPage
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.usage.graph.graph import CitationGraph
from hscaffold.module.spec.usage.name.name import PageName


class CandidatePairs:
    """The finder of the pairs of persona pages and of entity pages that may describe one thing (BR-F4-14).

    Attributes:
        FIELD_SHARE_MIN (ClassVar[float]): The share of fields from which two entities are a pair.
        PERSONA_KIND (ClassVar[str]): The kind code of a persona page.
        ENTITY_KIND (ClassVar[str]): The kind code of an entity page.
        USE_CASE_KIND (ClassVar[str]): The kind code of a use case page.
        UNREADABLE (ClassVar[str]): The notice of a glossary page that cannot be read.
        tree (SpecTree): The specifications read.
        graph (CitationGraph): The citations of the pages.
        names (PageName): The reader of the names.
        fields (EntityFields): The reader of the field names.
        glossary (GlossaryPage): The glossary page.
        notices (List[str]): What could not be compared.
        logger (Logger): The logger of the finder.
    """

    FIELD_SHARE_MIN: ClassVar[float] = 0.8
    PERSONA_KIND: ClassVar[str] = "u"
    ENTITY_KIND: ClassVar[str] = "e"
    USE_CASE_KIND: ClassVar[str] = "uc"
    UNREADABLE: ClassVar[str] = "The glossary page {page} cannot be read, so the duplicate check compared no alias."

    def __init__(
        self,
        tree: SpecTree,
        graph: Optional[CitationGraph] = None,
        names: Optional[PageName] = None,
        fields: Optional[EntityFields] = None,
        glossary: Optional[GlossaryPage] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the finder.

        Args:
            tree (SpecTree): The specifications read.
            graph (Optional[CitationGraph]): The citations of the pages, a default one when absent.
            names (Optional[PageName]): The reader of the names, a default one when absent.
            fields (Optional[EntityFields]): The reader of the field names, a default one when absent.
            glossary (Optional[GlossaryPage]): The glossary page, the default one when absent.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.tree = tree
        self.graph = graph if graph else CitationGraph(tree)
        self.names = names if names else PageName(tree)
        self.fields = fields if fields else EntityFields()
        self.glossary = glossary if glossary else GlossaryPage(tree)
        self.notices: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _of_kind(self, documents: Sequence[SpecDocument], code: str) -> List[SpecDocument]:
        """Keep the pages of one kind.

        Args:
            documents (Sequence[SpecDocument]): The pages.
            code (str): The kind code.

        Returns:
            List[SpecDocument]: The pages of that kind.
        """
        found: List[SpecDocument] = []
        for document in documents:
            kind = self.tree.kind_of(document)
            if kind is not None and kind.code == code:
                found.append(document)
        self.logger.debug("Kept %d pages of one kind.", len(found))
        return found

    def _name_matches(self, holders: Dict[str, List[int]]) -> Set[Tuple[int, int]]:
        """Find the pages whose names have one key.

        Args:
            holders (Dict[str, List[int]]): The positions of the pages of each name key, in increasing order.

        Returns:
            Set[Tuple[int, int]]: The positions of each pair, the smaller first.
        """
        found = {pair for positions in holders.values() for pair in combinations(positions, 2)}
        self.logger.debug("Found %d pairs with alike names.", len(found))
        return found

    def _alias_matches(self, holders: Dict[str, List[int]]) -> Set[Tuple[int, int]]:
        """Find the pages of which one is named by an alias of the name of the other.

        Args:
            holders (Dict[str, List[int]]): The positions of the pages of each name key.

        Returns:
            Set[Tuple[int, int]]: The positions of each pair, the smaller first.
        """
        found: Set[Tuple[int, int]] = set()
        for entry in self.aliases():
            for alias in entry.aliases:
                for one in holders.get(entry.term, []):
                    found.update((min(one, other), max(one, other)) for other in holders.get(alias, []) if other != one)
        self.logger.debug("Found %d pairs named by an alias.", len(found))
        return found

    def _field_matches(self, pages: Sequence[SpecDocument]) -> Dict[Tuple[int, int], List[str]]:
        """Find the entity pages that share most of their fields.

        Args:
            pages (Sequence[SpecDocument]): The entity pages.

        Returns:
            Dict[Tuple[int, int], List[str]]: The common field names, sorted, of each pair of positions.
        """
        sets = [set(self.fields.names(page)) for page in pages]
        filled = [position for position, names in enumerate(sets) if names]
        found: Dict[Tuple[int, int], List[str]] = {}
        for first, second in combinations(filled, 2):
            shared = sets[first] & sets[second]
            if len(shared) / max(len(sets[first]), len(sets[second])) >= self.FIELD_SHARE_MIN:
                found[(first, second)] = sorted(shared)
        self.logger.debug("Found %d pairs sharing their fields.", len(found))
        return found

    def _use_case_matches(self, pages: Sequence[SpecDocument]) -> Dict[Tuple[int, int], List[str]]:
        """Find the persona pages that exactly the same use cases cite.

        Args:
            pages (Sequence[SpecDocument]): The persona pages.

        Returns:
            Dict[Tuple[int, int], List[str]]: The use case IDs, sorted, of each pair of positions.
        """
        groups: Dict[Tuple[str, ...], List[int]] = {}
        for position, page in enumerate(pages):
            citers = self.graph.citers(str(self.tree.id_of(page)), codes=[self.USE_CASE_KIND])
            cases = tuple(sorted({str(self.tree.id_of(citer)) for citer in citers}))
            if cases:
                groups.setdefault(cases, []).append(position)
        found = {pair: list(cases) for cases, positions in groups.items() for pair in combinations(positions, 2)}
        self.logger.debug("Found %d pairs cited by the same use cases.", len(found))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def aliases(self) -> List[TermAliases]:
        """Read the aliases of the glossary terms, as name keys.

        Returns:
            List[TermAliases]: One per term key, sorted by term, with the keys of its aliases, sorted. Empty when
                there is no glossary page or when it cannot be read, which adds a notice once.

        Notes:
            - A term or an alias whose key is empty, such as a lone hyphen, names nothing and is left out.
        """
        if not self.glossary.exists():
            self.logger.debug("There is no glossary page, so no alias is compared.")
            return []
        try:
            rows = self.glossary.rows()
        except SEGlossaryUnreadable as error:
            self.logger.warning("No alias is compared: %s", type(error).__name__)
            notice = self.UNREADABLE.format(page=self.glossary.page or GlossaryPage.DEFAULT_PAGE)
            if notice not in self.notices:
                self.notices.append(notice)
            return []
        found: Dict[str, Set[str]] = {}
        for _, term in rows:
            found.setdefault(self.names.key(term.term), set()).update(self.names.key(alias) for alias in term.aliases)
        read = [TermAliases(term=term, aliases=sorted(keys - {""})) for term, keys in sorted(found.items()) if term]
        self.logger.debug("Read the aliases of %d terms.", len(read))
        return read

    def pairs(self, documents: Sequence[SpecDocument], kind: DuplicateKind) -> List[DuplicatePair]:
        """Compare pages of one kind two by two and keep the pairs with at least one reason.

        Args:
            documents (Sequence[SpecDocument]): The pages, all of one kind.
            kind (DuplicateKind): Their kind.

        Returns:
            List[DuplicatePair]: The possible pairs, sorted by their first then second page.
        """
        pages = sorted(documents, key=lambda document: document.relative)
        holders: Dict[str, List[int]] = {}
        for position, page in enumerate(pages):
            holders.setdefault(self.names.key(self.names.of(page)), []).append(position)
        named = self._name_matches(holders)
        aliased = self._alias_matches(holders)
        match kind:
            case DuplicateKind.ENTITY:
                reason, shared = DuplicateReason.FIELDS, self._field_matches(pages)
            case DuplicateKind.PERSONA:
                reason, shared = DuplicateReason.USE_CASES, self._use_case_matches(pages)
        found: List[DuplicatePair] = []
        for pair in sorted(named | aliased | set(shared)):
            matched = {DuplicateReason.NAME: named, DuplicateReason.ALIAS: aliased, reason: set(shared)}
            first, second = pages[pair[0]], pages[pair[1]]
            found.append(
                DuplicatePair(
                    kind=kind,
                    first=first.relative,
                    second=second.relative,
                    first_id=str(self.tree.id_of(first)),
                    second_id=str(self.tree.id_of(second)),
                    reasons=[each for each, positions in matched.items() if pair in positions],
                    shared=shared.get(pair, []),
                )
            )
        self.logger.info("Compared %d pages and found %d possible pairs.", len(pages), len(found))
        return found

    def candidates(self, documents: Sequence[SpecDocument]) -> List[DuplicatePair]:
        """Find the possible pairs of the persona pages, then those of the entity pages.

        Args:
            documents (Sequence[SpecDocument]): The pages, of any kind.

        Returns:
            List[DuplicatePair]: The pairs. A persona and an entity are never paired.
        """
        self.notices.clear()
        personas = self.pairs(self._of_kind(documents, self.PERSONA_KIND), DuplicateKind.PERSONA)
        entities = self.pairs(self._of_kind(documents, self.ENTITY_KIND), DuplicateKind.ENTITY)
        self.logger.info("Found %d persona pairs and %d entity pairs.", len(personas), len(entities))
        return personas + entities
