from __future__ import annotations

# Standard library imports
import re
from decimal import Decimal, InvalidOperation
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.model.module.spec.change.contradiction.contradiction import SpecChangeContradiction
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SpecChangeContradictionSearch:
    """The search for contradictions between the pages a proposal changes and the other pages.

    Attributes:
        SHARED_IDS_MIN (ClassVar[int]): The fewest IDs two pages cite in common for them to be compared.
        LINE (ClassVar[str]): The pattern of one line of a page.
        MEASURE (ClassVar[str]): The pattern of a number then its unit, a percent sign or a lower case word.
        PERCENT (ClassVar[str]): The unit of a percentage.
        PLURAL (ClassVar[str]): The final letter of a plural unit, left out when reading and added when writing.
        JOINING (ClassVar[Tuple[str, ...]]): The words that join two things and are no unit.
        OPTIONS (ClassVar[Tuple[str, ...]]): The answers to every contradiction, the recommended one first.
        logger (Logger): The logger of the search.

    Notes:
        - It uses plain text rules only, no model and no network.
        - It returns questions to ask and decides nothing: it reads no file and writes none.
    """

    SHARED_IDS_MIN: ClassVar[int] = 2
    LINE: ClassVar[str] = r"^[^\n]*$"
    MEASURE: ClassVar[str] = r"(?<![\w.])(\d+(?:\.\d+)?)\s*(%|[a-z]+(?![A-Za-z0-9_]))"
    PERCENT: ClassVar[str] = "%"
    PLURAL: ClassVar[str] = "s"
    JOINING: ClassVar[Tuple[str, ...]] = ("and", "at", "in", "of", "or", "to")
    OPTIONS: ClassVar[Tuple[str, ...]] = (
        "The proposal's value holds (recommended).",
        "The other page's value holds.",
        "Both hold, for different cases.",
        "Neither holds.",
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the search.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _measures(self, text: str) -> List[Tuple[Decimal, str, str]]:
        """Read the measures of a line that holds no ID and no link target.

        Args:
            text (str): The line, with its IDs and link targets already removed.

        Returns:
            List[Tuple[Decimal, str, str]]: The value, the value as written and the unit of each measure, in the
                order of the line.
        """
        found: List[Tuple[Decimal, str, str]] = []
        for match in re.finditer(self.MEASURE, text):
            unit = match.group(2)
            if unit in self.JOINING:
                continue
            if unit != self.PERCENT:
                unit = unit.removesuffix(self.PLURAL)
            try:
                found.append((Decimal(match.group(1)), match.group(1), unit))
            except InvalidOperation:
                continue
        self.logger.debug("Read %d measures.", len(found))
        return found

    def _profile(
        self, tree: SpecTree, document: SpecDocument
    ) -> Tuple[Set[str], List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]]]:
        """Read the IDs a page cites and, on each line that cites one, its measures.

        Args:
            tree (SpecTree): The tree, for its citation pattern and the ID of the page.
            document (SpecDocument): The page.

        Returns:
            Tuple[Set[str], List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]]]: The IDs cited, the page's own
                one included, then for each line outside code that cites an ID, its number, its IDs and its measures.
        """
        pattern = tree.citation_pattern()
        cited: Set[str] = set()
        own = tree.id_of(document)
        if own is not None:
            cited.add(own)
        lines: List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]] = []
        for number, text in document.matches(self.LINE):
            ids = set(re.findall(pattern, text))
            if not ids:
                continue
            cited.update(ids)
            bare = re.sub(pattern, " ", re.sub(SpecDocument.INLINE_LINK, "]", text))
            lines.append((number, ids, self._measures(bare)))
        self.logger.debug("Read %d IDs and %d lines of %s.", len(cited), len(lines), document.relative)
        return cited, lines

    def _values(
        self, lines: List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]], shared: Set[str]
    ) -> Dict[Tuple[str, str], Dict[Decimal, Tuple[int, str]]]:
        """Gather the measures given to the shared IDs.

        Args:
            lines (List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]]): The lines of a page.
            shared (Set[str]): The IDs both pages cite.

        Returns:
            Dict[Tuple[str, str], Dict[Decimal, Tuple[int, str]]]: For each ID and unit, each value with the first
                line that gives it and its text.
        """
        gathered: Dict[Tuple[str, str], Dict[Decimal, Tuple[int, str]]] = {}
        for number, ids, measures in lines:
            for spec_id in ids & shared:
                for value, written, unit in measures:
                    gathered.setdefault((spec_id, unit), {}).setdefault(value, (number, written))
        self.logger.debug("Gathered the measures of %d IDs and units.", len(gathered))
        return gathered

    def _compare(
        self,
        page: SpecDocument,
        other: SpecDocument,
        first: Tuple[Set[str], List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]]],
        second: Tuple[Set[str], List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]]],
    ) -> Optional[SpecChangeContradiction]:
        """Compare two pages.

        Args:
            page (SpecDocument): The changed page.
            other (SpecDocument): The other page.
            first (Tuple[Set[str], List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]]]): The profile of the
                changed page.
            second (Tuple[Set[str], List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]]]): The profile of the
                other page.

        Returns:
            Optional[SpecChangeContradiction]: The contradiction, or ``None`` when the pages share too few IDs or
                agree.
        """
        shared = first[0] & second[0]
        if len(shared) < self.SHARED_IDS_MIN:
            return None
        mine = self._values(first[1], shared)
        theirs = self._values(second[1], shared)
        found: List[Tuple[int, int, str, str]] = []
        for key in sorted(set(mine) & set(theirs)):
            if set(mine[key]) & set(theirs[key]):
                continue
            found.append(
                (min(line for line, _ in mine[key].values()), min(line for line, _ in theirs[key].values()), *key)
            )
        if not found:
            return None
        found.sort(key=lambda each: (each[0], each[2], each[3]))
        spec_id, unit = found[0][2], found[0][3]
        proposal = self._text(mine[(spec_id, unit)], unit)
        existing = self._text(theirs[(spec_id, unit)], unit)
        finding = f"{spec_id} gives {proposal} here and {existing} in {other.relative}."
        self.logger.debug("Found a contradiction on %s between %s and %s.", spec_id, page.relative, other.relative)
        return SpecChangeContradiction(
            page=page.relative,
            line=min(each[0] for each in found),
            other_page=other.relative,
            other_line=min(each[1] for each in found),
            finding=finding,
            options=list(self.OPTIONS),
        )

    def _text(self, values: Dict[Decimal, Tuple[int, str]], unit: str) -> str:
        """Write the values of one ID and unit.

        Args:
            values (Dict[Decimal, Tuple[int, str]]): Each value with its first line and its text.
            unit (str): The unit.

        Returns:
            str: The values as written, in the order of the page, such as ``1 second`` or ``25 or 30 seconds``.
        """
        ordered = sorted(values.values())
        written = " or ".join(text for _, text in ordered)
        self.logger.debug("Wrote %d values in %s.", len(ordered), unit)
        if unit == self.PERCENT:
            return f"{written}{unit}"
        single_one = len(ordered) == 1 and next(iter(values)) == 1
        return f"{written} {unit}" if single_one else f"{written} {unit}{self.PLURAL}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def search(self, tree: SpecTree, changed: Sequence[Path]) -> List[SpecChangeContradiction]:
        """Search the other pages for what the changed pages contradict.

        Args:
            tree (SpecTree): The tree, with every page added.
            changed (Sequence[Path]): The pages the proposal changes.

        Returns:
            List[SpecChangeContradiction]: The questions to ask, at most one for each pair of a changed page and
                another page, sorted by page, line and other page.

        Notes:
            - Each page is read once: its IDs are collected before the pairs are compared.
            - Two changed pages are compared with each other once, from the side of the first one given.
        """
        profiles: Dict[str, Tuple[Set[str], List[Tuple[int, Set[str], List[Tuple[Decimal, str, str]]]]]] = {}
        documents: List[SpecDocument] = []
        for path in changed:
            document = tree.document(path)
            if document is not None and document not in documents:
                documents.append(document)
        others = tree.pages()
        found: List[SpecChangeContradiction] = []
        for position, page in enumerate(documents):
            if page.relative not in profiles:
                profiles[page.relative] = self._profile(tree, page)
            for other in others:
                if other is page or other in documents[:position]:
                    continue
                if other.relative not in profiles:
                    profiles[other.relative] = self._profile(tree, other)
                contradiction = self._compare(page, other, profiles[page.relative], profiles[other.relative])
                if contradiction is not None:
                    found.append(contradiction)
        found.sort(key=lambda each: (each.page, each.line, each.other_page))
        self.logger.info("Found %d contradictions.", len(found))
        return found
