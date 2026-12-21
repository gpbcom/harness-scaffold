from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.model.module.spec.wording.catalog.catalog import WordingCatalog
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.wording.catalog.catalog import WordingCatalogSection
from hscaffold.module.spec.wording.statement.statement import SpecStatementReader


class MeasureCheck(SemanticCheck):
    """The measure check of BR-F4-09, which asks about a quality word that has no measure and no target.

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The name of the check.
        TARGET (ClassVar[str]): The pattern of a number with its unit, taken as a target.
        OPTIONS_MAX (ClassVar[int]): The most targets proposed from the other numbers of a page.
        FINDING (ClassVar[str]): The template of the finding, filled with the quality word.
        TARGET_LABEL (ClassVar[str]): The template of the option that gives a target found on the page.
        TARGET_REASON (ClassVar[str]): Why a target of the page is proposed.
        MEASURE_LABEL (ClassVar[str]): The label of the option that asks for a measure and a target.
        PROVEN_LABEL (ClassVar[str]): The label of the option that keeps a requirement a test proves.
        WORD_PATTERN (ClassVar[str]): The pattern of the whole-word match of a quality word, before its escaping.
        catalog(Optional[WordingCatalog]): The wording catalogue, read lazily when none is given.
        reader (SpecStatementReader): The reader of the statements of a page.
        logger (Logger): The logger of the check.

    Notes:
        - Proposes no edit and never writes a file (BR-F4-08).
    """

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.MEASURE
    TARGET: ClassVar[str] = r"\d+(?:[.,]\d+)?(?:\s*%|\s+[A-Za-z]+)?"
    OPTIONS_MAX: ClassVar[int] = 3
    FINDING: ClassVar[str] = '"{word}" gives no measure and no target: which measure, and which target?'
    TARGET_LABEL: ClassVar[str] = "Give it the target {target}"
    TARGET_REASON: ClassVar[str] = "The page already states this number."
    MEASURE_LABEL: ClassVar[str] = "Give a measure and a target"
    PROVEN_LABEL: ClassVar[str] = "Keep it as a requirement a test proves true or false"
    WORD_PATTERN: ClassVar[str] = r"(?i)(?<![\w-])%s(?![\w-])"

    def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            catalog(Optional[WordingCatalog]): The wording catalogue, the shipped one on first use when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.catalog = catalog
        self.reader = SpecStatementReader()

    ############################
    # Internal Helpers Methods #
    ############################

    def _first_word(self, text: str, words: List[str]) -> Optional[str]:
        """Find the first quality word of a statement, as the catalogue writes it.

        Args:
            text (str): The statement.
            words (List[str]): The quality words of the catalogue.

        Returns:
            Optional[str]: The word that starts earliest in the statement, or ``None`` when there is none.
        """
        best: Optional[Tuple[int, str]] = None
        for word in words:
            found = re.search(self.WORD_PATTERN % re.escape(word), text)
            if found and (best is None or found.start() < best[0]):
                best = (found.start(), word)
        self.logger.debug("Quality word of %r: %s.", text, best[1] if best else None)
        return best[1] if best else None

    def _targets(self, statements: List[Tuple[int, str]], own_line: int) -> List[str]:
        """List the distinct targets of the other statements of a page, in page order.

        Args:
            statements (List[Tuple[int, str]]): The statements of the page, each with its line.
            own_line (int): The line of the statement asked about, left out.

        Returns:
            List[str]: At most ``OPTIONS_MAX`` targets.
        """
        targets: List[str] = []
        for line, text in statements:
            if line == own_line:
                continue
            for found in re.finditer(self.TARGET, text):
                target = found.group(0).strip()
                if target not in targets:
                    targets.append(target)
        self.logger.debug("Found %d targets on the page.", len(targets))
        return targets[: self.OPTIONS_MAX]

    def _options(self, targets: List[str]) -> List[ClarificationOption]:
        """Build the options of one finding, the recommended one first.

        Args:
            targets (List[str]): The targets taken from the page.

        Returns:
            List[ClarificationOption]: One option per target, then the measure and the proven requirement.
        """
        options = [
            ClarificationOption(label=self.TARGET_LABEL.format(target=target), reason=self.TARGET_REASON)
            for target in targets
        ]
        options.append(ClarificationOption(label=self.MEASURE_LABEL))
        options.append(ClarificationOption(label=self.PROVEN_LABEL))
        self.logger.debug("Built %d options.", len(options))
        return options

    def _page(self, document: SpecDocument, wording: WordingCatalog) -> List[ClarificationFinding]:
        """Find the quality words without a measure on one page.

        Args:
            document (SpecDocument): The page.
            wording (WordingCatalog): The wording catalogue.

        Returns:
            List[ClarificationFinding]: One finding per statement with a quality word and no digit.
        """
        statements = self.reader.statements(document)
        findings: List[ClarificationFinding] = []
        for line, text in statements:
            if re.search(r"\d", text):
                continue
            word = self._first_word(text, wording.quality_words)
            if word is None:
                continue
            findings.append(
                self._clarification(
                    document, line, self.FINDING.format(word=word), self._options(self._targets(statements, line))
                )
            )
        self.logger.debug("Found %d findings on %s.", len(findings), document.relative)
        return findings

    ############################
    # Publicly Exposed Methods #
    ############################

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Ask which measure and which target a quality word has.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The configuration of the project, not read.

        Returns:
            List[ClarificationFinding]: The findings, sorted by page, line and text.

        Raises:
            SEWordingCatalogUnreadable: If no catalogue was given and the shipped section cannot be read.
        """
        if self.catalog is None:
            self.catalog = WordingCatalogSection().catalog()
        wording = self.catalog
        findings: List[ClarificationFinding] = []
        for document in tree.pages():
            findings.extend(self._page(document, wording))
        findings.sort(key=lambda item: (item.page, item.line, item.finding))
        self.logger.info("Found %d quality words without a measure.", len(findings))
        return findings
