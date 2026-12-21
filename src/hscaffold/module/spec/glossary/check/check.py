from __future__ import annotations

# Standard library imports
import difflib
import re
from bisect import bisect_right
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.model.module.spec.glossary.term.term import GlossaryTerm
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.glossary.exception import SEGlossaryUnreadable
from hscaffold.module.spec.glossary.page.page import GlossaryPage
from hscaffold.module.spec.glossary.variant.variant import GlossaryVariant
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class GlossaryCheck(SemanticCheck):
    """The check that asks about the words of the pages that the glossary does not settle.

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The name of the check.
        CANDIDATE (ClassVar[str]): The pattern of a bold text on one line, its text in group 1.
        CANDIDATE_WORDS_MAX (ClassVar[int]): The most words of a bold text that can be a new term.
        NEAREST_CUTOFF (ClassVar[float]): The least likeness of a nearest glossary term, from 0 to 1.
        UNREADABLE (ClassVar[str]): The notice given when the glossary page cannot be read.
        ENDINGS (ClassVar[Tuple[str, ...]]): The ends that make a bold text a label rather than a term.
        page (Optional[str]): The glossary page below the specifications folder, the default page when ``None``.
        logger (Logger): The logger of the check.

    Notes:
        - **It only asks: it never writes a page and never changes the exit code** (BR-F4-08).
        - The detection is deterministic and uses no AI tool.
        - Each pattern is compiled once per run and the masked text of each page is read once.
    """

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.GLOSSARY
    CANDIDATE: ClassVar[str] = r"\*\*([^*\n]+)\*\*"
    CANDIDATE_WORDS_MAX: ClassVar[int] = 4
    NEAREST_CUTOFF: ClassVar[float] = 0.6
    UNREADABLE: ClassVar[str] = (
        "The glossary page {page} cannot be read, so the glossary and drift checks were skipped."  # noqa: E501
    )
    ENDINGS: ClassVar[Tuple[str, ...]] = (":", ".", ",", "!", "?")

    def __init__(self, page: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            page (Optional[str]): The glossary page below the specifications folder, the default page when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.page = page

    ############################
    # Internal Helpers Methods #
    ############################

    def _line(self, document: SpecDocument, offset: int) -> int:
        """Give the line of an offset of the masked text of a page.

        Args:
            document (SpecDocument): The page.
            offset (int): The offset in its masked text.

        Returns:
            int: The line, from 1.

        Notes:
            - Runs for every event: ``questions`` logs the counts.
        """
        return bisect_right(document.offsets, offset)

    def _glossary_findings(
        self, document: SpecDocument, rows: List[Tuple[int, GlossaryTerm]], variant: GlossaryVariant
    ) -> List[ClarificationFinding]:
        """Find the terms that the glossary page defines twice and the aliases that are terms.

        Args:
            document (SpecDocument): The glossary page.
            rows (List[Tuple[int, GlossaryTerm]]): The line and the term of each row.
            variant (GlossaryVariant): The normaliser of the words.

        Returns:
            List[ClarificationFinding]: The findings, in page order.
        """
        found: List[ClarificationFinding] = []
        firsts: Dict[str, int] = {}
        for line, row in rows:
            key = variant.normalised(row.term)
            if key in firsts:
                found.append(
                    self._clarification(
                        document,
                        line,
                        f"The glossary defines {row.term!r} twice, also on line {firsts[key]}.",
                        [
                            ClarificationOption(label=f"Keep one row of {row.term!r}"),
                            ClarificationOption(label="Keep both rows"),
                        ],
                    )
                )
            else:
                firsts[key] = line
        for line, row in rows:
            for alias in row.aliases:
                if variant.normalised(alias) in firsts:
                    found.append(
                        self._clarification(
                            document,
                            line,
                            f"The glossary gives {alias!r} as an alias of {row.term!r} and as a term of its own.",
                            [
                                ClarificationOption(label=f"Keep {alias!r} as a term only"),
                                ClarificationOption(label=f"Keep {alias!r} as an alias of {row.term!r} only"),
                            ],
                        )
                    )
        self.logger.debug("Found %d problems in the %d rows of the glossary.", len(found), len(rows))
        return found

    def _other_page(self, tree: SpecTree, glossary: str, current: str, exact: re.Pattern[str]) -> str:
        """Find another page that uses a glossary term as written.

        Args:
            tree (SpecTree): The parsed specifications.
            glossary (str): The glossary page path.
            current (str): The page that holds the second word.
            exact (re.Pattern[str]): The compiled exact pattern of the term.

        Returns:
            str: The first other page that matches, the glossary page when none does.
        """
        for document in tree.pages():
            if document.relative in (current, glossary):
                continue
            if exact.search(document.masked):
                self.logger.debug("Another page uses the term as written.")
                return document.relative
        self.logger.debug("No other page uses the term as written.")
        return glossary

    def _page_findings(
        self,
        tree: SpecTree,
        document: SpecDocument,
        glossary: str,
        rows: List[Tuple[int, GlossaryTerm]],
        exceptions: Set[str],
        variant: GlossaryVariant,
        compiled: List[Tuple[re.Pattern[str], re.Pattern[str], Set[str], List[re.Pattern[str]]]],
        others: Dict[int, str],
    ) -> List[ClarificationFinding]:
        """Find the words of one page that the glossary does not settle.

        Args:
            tree (SpecTree): The parsed specifications.
            document (SpecDocument): The page.
            glossary (str): The glossary page path.
            rows (List[Tuple[int, GlossaryTerm]]): The line and the term of each glossary row.
            exceptions (Set[str]): The normalised words of ordinary English.
            variant (GlossaryVariant): The normaliser of the words.
            compiled (List[Tuple[re.Pattern[str], re.Pattern[str], Set[str], List[re.Pattern[str]]]]):
                For each row, its stem pattern, its exact pattern, the normalised texts of its term and
                aliases, and the exact pattern of each alias.
            others (Dict[int, str]): The pages already found for each row, filled as needed.

        Returns:
            List[ClarificationFinding]: The findings of the page, by line.
        """
        text = document.masked
        seen: Set[str] = set()
        found: List[Tuple[int, ClarificationFinding]] = []
        known = {text_ for _, _, own, _ in compiled for text_ in own}
        for index, (_, row) in enumerate(rows):
            stem, exact, own, alias_exacts = compiled[index]
            for match in stem.finditer(text):
                spelling = match.group(0)
                normal = variant.normalised(spelling)
                if normal in own or normal in seen:
                    continue
                if exact.fullmatch(spelling) or any(alias.fullmatch(spelling) for alias in alias_exacts):
                    continue
                seen.add(normal)
                if index not in others:
                    others[index] = self._other_page(tree, glossary, document.relative, exact)
                found.append(
                    (
                        match.start(),
                        self._clarification(
                            document,
                            self._line(document, match.start()),
                            f"{spelling!r} looks like a second word for the glossary term {row.term!r}, "
                            f"used on {others[index]}.",
                            [
                                ClarificationOption(label=f"Use the glossary term {row.term!r}"),
                                ClarificationOption(label=f"Record {spelling!r} as an alias of {row.term!r}"),
                                ClarificationOption(label=f"Keep {spelling!r} as a new term"),
                            ],
                        ),
                    )
                )
            for alias, alias_exact in zip(row.aliases, alias_exacts, strict=True):
                alias_match = alias_exact.search(text)
                if alias_match is not None and f"hint:{alias}" not in seen:
                    seen.add(f"hint:{alias}")
                    self.notices.append(
                        f"Hint: {document.relative} line {self._line(document, alias_match.start())} "
                        f"says {alias!r}, the glossary's main word is {row.term!r}."
                    )
        found.extend(self._candidates(document, rows, exceptions, variant, compiled, known, seen))
        found.sort(key=lambda item: item[0])
        self.logger.debug("Found %d questions on a page.", len(found))
        return [item[1] for item in found]

    def _candidates(
        self,
        document: SpecDocument,
        rows: List[Tuple[int, GlossaryTerm]],
        exceptions: Set[str],
        variant: GlossaryVariant,
        compiled: List[Tuple[re.Pattern[str], re.Pattern[str], Set[str], List[re.Pattern[str]]]],
        known: Set[str],
        seen: Set[str],
    ) -> List[Tuple[int, ClarificationFinding]]:
        """Find the bold texts of a page that are no glossary term.

        Args:
            document (SpecDocument): The page.
            rows (List[Tuple[int, GlossaryTerm]]): The line and the term of each glossary row.
            exceptions (Set[str]): The normalised words of ordinary English.
            variant (GlossaryVariant): The normaliser of the words.
            compiled (List[Tuple[re.Pattern[str], re.Pattern[str], Set[str], List[re.Pattern[str]]]]):
                The patterns of each row.
            known (Set[str]): The normalised terms and aliases.
            seen (Set[str]): The normalised texts already found on the page, added to.

        Returns:
            List[Tuple[int, ClarificationFinding]]: The offset and the finding of each absent term.
        """
        terms = {variant.normalised(row.term): row.term for _, row in rows}
        found: List[Tuple[int, ClarificationFinding]] = []
        for match in re.finditer(self.CANDIDATE, document.masked):
            candidate = match.group(1).strip()
            if not candidate or len(candidate.split()) > self.CANDIDATE_WORDS_MAX:
                continue
            if not any(char.isalpha() for char in candidate) or candidate.endswith(self.ENDINGS):
                continue
            normal = variant.normalised(candidate)
            if normal in seen or normal in known or normal in exceptions:
                continue
            if any(stem.search(candidate) for stem, _, _, _ in compiled):
                continue
            seen.add(normal)
            nearest = difflib.get_close_matches(normal, list(terms), n=1, cutoff=self.NEAREST_CUTOFF)
            if nearest:
                options = [
                    ClarificationOption(label=f"Use the glossary term {terms[nearest[0]]!r}"),
                    ClarificationOption(label=f"Add {candidate!r} to the glossary"),
                ]
            else:
                options = [
                    ClarificationOption(label=f"Add {candidate!r} to the glossary"),
                    ClarificationOption(label=f"Keep {candidate!r}, it is ordinary English"),
                ]
            found.append(
                (
                    match.start(),
                    self._clarification(
                        document,
                        self._line(document, match.start()),
                        f"{candidate!r} is not in the glossary.",
                        options,
                    ),
                )
            )
        self.logger.debug("Found %d bold texts outside the glossary on a page.", len(found))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Find the words that the glossary does not settle.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The configuration of the project, not read.

        Returns:
            List[ClarificationFinding]: The findings, none when the glossary page cannot be read.

        Notes:
            - It never raises: an unreadable glossary page gives a notice and a warning.
            - The pages of the tree are added when it holds none yet.
        """
        self.notices = []
        glossary = GlossaryPage(tree, self.page)
        if not glossary.exists():
            missing = glossary.page
            document = SpecDocument(tree.folder / missing, missing, "")
            self.logger.info("The specifications have no glossary page %s.", missing)
            return [
                self._clarification(
                    document,
                    1,
                    f"The specifications have no glossary page {missing}.",
                    [
                        ClarificationOption(label=f"Create the glossary page {missing}"),
                        ClarificationOption(label="Go on without a glossary"),
                    ],
                )
            ]
        try:
            page_document = glossary.document()
            rows = glossary.rows()
            exceptions = set(glossary.exceptions())
        except SEGlossaryUnreadable:
            self.logger.warning("The glossary page %s cannot be read.", glossary.page)
            self.notices = [self.UNREADABLE.format(page=glossary.page)]
            return []
        variant = glossary.variant
        for source in tree.paths():
            tree.add(source)
        found = self._glossary_findings(page_document, rows, variant)
        compiled = [
            (
                re.compile(variant.pattern(row.term)),
                re.compile(variant.exact(row.term)),
                {variant.normalised(text) for text in [row.term, *row.aliases]},
                [re.compile(variant.exact(alias)) for alias in row.aliases],
            )
            for _, row in rows
        ]
        others: Dict[int, str] = {}
        for document in tree.pages():
            if document.relative == glossary.page:
                continue
            found.extend(
                self._page_findings(tree, document, glossary.page, rows, exceptions, variant, compiled, others)
            )
        self.logger.info("The glossary check found %d questions and %d hints.", len(found), len(self.notices))
        return found
