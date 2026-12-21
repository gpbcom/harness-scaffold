from __future__ import annotations

# Standard library imports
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
from hscaffold.module.spec.glossary.check.check import GlossaryCheck
from hscaffold.module.spec.glossary.exception import SEGlossaryUnreadable
from hscaffold.module.spec.glossary.page.page import GlossaryPage
from hscaffold.module.spec.glossary.variant.variant import GlossaryVariant
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class DriftCheck(SemanticCheck):
    """The check that asks about other spellings and other senses of the glossary terms across the corpus.

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The name of the check.
        DEFINITION (ClassVar[str]): The pattern of a line that starts with a bold text and a colon, the bold text in
            group 1.
        WORD (ClassVar[str]): The pattern of a word of a page.
        GAP (ClassVar[str]): The pattern of what may lie between two words of one run.
        page (Optional[str]): The glossary page below the specifications folder, the default page when ``None``.
        logger (Logger): The logger of the check.

    Notes:
        - **It only asks: it never writes a page and never changes the exit code** (BR-F4-08).
        - The detection is deterministic and uses no AI tool.
        - The words of each page are read once and looked up in a dictionary of keys, one entry per term or alias.
    """

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.DRIFT
    DEFINITION: ClassVar[str] = r"^[ \t]*(?:(?:[-*]|\d+\.)[ \t]+)?\*\*([^*\n]+?)(?::\*\*|\*\*:)"
    WORD: ClassVar[str] = r"[A-Za-z0-9]+"
    GAP: ClassVar[str] = r"[\s-]+"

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

    def _spellings(
        self,
        document: SpecDocument,
        variant: GlossaryVariant,
        keys: Dict[str, List[Tuple[str, int]]],
        known: Dict[str, str],
        owns: Dict[str, Set[str]],
        words_max: int,
    ) -> List[Tuple[int, ClarificationFinding]]:
        """Find the runs of words of a page that spell a glossary term another way.

        Args:
            document (SpecDocument): The page.
            variant (GlossaryVariant): The normaliser of the words.
            keys (Dict[str, List[Tuple[str, int]]]): For each key, the terms it belongs to and their word counts.
            known (Dict[str, str]): The term of each normalised term or alias.
            owns (Dict[str, Set[str]]): The normalised texts of each term and its aliases.
            words_max (int): The most words of a run to read.

        Returns:
            List[Tuple[int, ClarificationFinding]]: The offset and the finding of each other spelling.
        """
        found: List[Tuple[int, ClarificationFinding]] = []
        seen: Set[str] = set()
        cache: Dict[str, str] = {}
        text = document.masked
        words = [(match.start(), match.end(), match.group(0)) for match in re.finditer(self.WORD, text)]
        normal_words: List[str] = []
        for _, _, word in words:
            if word not in cache:
                cache[word] = variant.normalised(word)
            normal_words.append(cache[word])
        gaps = re.compile(self.GAP)
        for first in range(len(words)):
            joined = ""
            for last in range(first, min(first + words_max, len(words))):
                if last > first and not gaps.fullmatch(text[words[last - 1][1] : words[last][0]]):
                    break
                joined += normal_words[last]
                entries = keys.get(joined)
                if entries is None:
                    continue
                normal = " ".join(normal_words[first : last + 1])
                if normal in known or normal in seen:
                    continue
                for term, term_words in entries:
                    if last - first + 1 > term_words + 1 or normal in owns[term]:
                        continue
                    seen.add(normal)
                    spelling = text[words[first][0] : words[last][1]]
                    found.append(
                        (
                            words[first][0],
                            self._clarification(
                                document,
                                self._line(document, words[first][0]),
                                f"{spelling!r} is another spelling of the glossary term {term!r}.",
                                [
                                    ClarificationOption(label=f"Write it {term!r}"),
                                    ClarificationOption(label=f"Record {spelling!r} as an alias of {term!r}"),
                                ],
                            ),
                        )
                    )
                    break
        self.logger.debug("Found %d other spellings on a page.", len(found))
        return found

    def _senses(
        self, document: SpecDocument, variant: GlossaryVariant, known: Dict[str, str]
    ) -> List[Tuple[int, ClarificationFinding]]:
        """Find the lines of a page that define a glossary term again.

        Args:
            document (SpecDocument): The page.
            variant (GlossaryVariant): The normaliser of the words.
            known (Dict[str, str]): The term of each normalised term or alias.

        Returns:
            List[Tuple[int, ClarificationFinding]]: The offset and the finding of each other sense.
        """
        found: List[Tuple[int, ClarificationFinding]] = []
        seen: Set[str] = set()
        for match in re.finditer(self.DEFINITION, document.masked, re.MULTILINE):
            word = match.group(1).strip().rstrip(":").strip()
            normal = variant.normalised(word)
            if normal not in known or normal in seen:
                continue
            seen.add(normal)
            term = known[normal]
            found.append(
                (
                    match.start(1),
                    self._clarification(
                        document,
                        self._line(document, match.start(1)),
                        f"The page defines {word!r} again, in a sense the glossary may not give it.",
                        [
                            ClarificationOption(label=f"Use the glossary's sense of {term!r}"),
                            ClarificationOption(label="Give this sense a term of its own in the glossary"),
                        ],
                    ),
                )
            )
        self.logger.debug("Found %d other senses on a page.", len(found))
        return found

    def _index(
        self, rows: List[Tuple[int, GlossaryTerm]], variant: GlossaryVariant
    ) -> Tuple[Dict[str, List[Tuple[str, int]]], Dict[str, str], Dict[str, Set[str]], int]:
        """Index the terms and aliases of the glossary by key.

        Args:
            rows (List[Tuple[int, GlossaryTerm]]): The line and the term of each glossary row.
            variant (GlossaryVariant): The normaliser of the words.

        Returns:
            Tuple[Dict[str, List[Tuple[str, int]]], Dict[str, str], Dict[str, Set[str]], int]: The terms and word
                counts of each key, the term of each normalised text, the normalised texts of each term, and the most
                words of a run to read.
        """
        keys: Dict[str, List[Tuple[str, int]]] = {}
        known: Dict[str, str] = {}
        owns: Dict[str, Set[str]] = {}
        words_max = 1
        for _, row in rows:
            owns.setdefault(row.term, set())
            for text in [row.term, *row.aliases]:
                normal = variant.normalised(text)
                count = len(normal.split())
                if not normal:
                    continue
                known.setdefault(normal, row.term)
                owns[row.term].add(normal)
                keys.setdefault(variant.key(text), []).append((row.term, count))
                words_max = max(words_max, count + 1)
        self.logger.debug("Indexed %d keys from %d rows.", len(keys), len(rows))
        return keys, known, owns, words_max

    ############################
    # Publicly Exposed Methods #
    ############################

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Find the other spellings and the other senses of the glossary terms.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The configuration of the project, not read.

        Returns:
            List[ClarificationFinding]: The findings, none when there is no glossary page or it cannot be read.

        Notes:
            - It never raises: an unreadable glossary page gives a notice and a warning.
            - The glossary page itself is not read for drift.
        """
        self.notices = []
        glossary = GlossaryPage(tree, self.page)
        if not glossary.exists():
            self.logger.info("The specifications have no glossary page %s.", glossary.page)
            return []
        try:
            glossary.document()
            rows = glossary.rows()
        except SEGlossaryUnreadable:
            self.logger.warning("The glossary page %s cannot be read.", glossary.page)
            self.notices = [GlossaryCheck.UNREADABLE.format(page=glossary.page)]
            return []
        variant = glossary.variant
        for source in tree.paths():
            tree.add(source)
        keys, known, owns, words_max = self._index(rows, variant)
        found: List[ClarificationFinding] = []
        for document in tree.pages():
            if document.relative == glossary.page:
                continue
            items = self._spellings(document, variant, keys, known, owns, words_max)
            items.extend(self._senses(document, variant, known))
            items.sort(key=lambda item: item[0])
            found.extend(item[1] for item in items)
        self.logger.info("The drift check found %d questions in %d pages.", len(found), len(tree.pages()))
        return found
