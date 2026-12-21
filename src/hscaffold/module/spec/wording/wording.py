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


class WordingCheck(SemanticCheck):
    """The wording check of UC-F4-08: requirement words, scenario, placeholders, length and vague words.

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The name of the check.
        WORDS_TEXT (ClassVar[str]): The finding when a requirement uses no requirement word.
        WORDS_OPTION (ClassVar[str]): The label that proposes one requirement word.
        OPEN_QUESTION_OPTION (ClassVar[str]): The label that proposes to link an open question.
        SCENARIO_TEXT (ClassVar[str]): The finding when a requirement has no scenario.
        SCENARIO_ADD_OPTION (ClassVar[str]): The label that proposes to add a scenario.
        SCENARIO_LINK_OPTION (ClassVar[str]): The label that proposes to link the test.
        PLACEHOLDER_TEXT (ClassVar[str]): The finding when a placeholder is left on a line.
        PLACEHOLDER_OPTION (ClassVar[str]): The label that proposes to replace the placeholder.
        LENGTH_TEXT (ClassVar[str]): The finding when a statement is too long.
        LENGTH_SPLIT_OPTION (ClassVar[str]): The label that proposes to split the statement.
        LENGTH_SHORTEN_OPTION (ClassVar[str]): The label that proposes to shorten the statement.
        VAGUE_TEXT (ClassVar[str]): The finding when a vague word is used.
        VAGUE_MEASURE_OPTION (ClassVar[str]): The label that proposes a measure for the vague word.
        VAGUE_GLOSSARY_OPTION (ClassVar[str]): The label that proposes to define the word in the glossary.
        WORDS_SEPARATOR (ClassVar[str]): The separator between the requirement words of the finding.
        HEADINGS_SEPARATOR (ClassVar[str]): The separator between the scenario headings of the finding.
        catalog(Optional[WordingCatalog]): The settings, read on the first call when ``None``.
        reader (SpecStatementReader): The reader of the statements of a page.
        logger (Logger): The logger of the check.
    """

    NAME: ClassVar[ClarificationCheck] = ClarificationCheck.WORDING
    WORDS_TEXT: ClassVar[str] = "The requirement uses none of {words}."
    WORDS_OPTION: ClassVar[str] = "Write it with {word}"
    OPEN_QUESTION_OPTION: ClassVar[str] = "Link an open question instead"
    SCENARIO_TEXT: ClassVar[str] = "The requirement has no scenario under {headings}."
    SCENARIO_ADD_OPTION: ClassVar[str] = "Add a scenario under {headings}"
    SCENARIO_LINK_OPTION: ClassVar[str] = "Link the test that proves it"
    PLACEHOLDER_TEXT: ClassVar[str] = '"{word}" is left on this line.'
    PLACEHOLDER_OPTION: ClassVar[str] = "Replace {word} with the missing fact"
    LENGTH_TEXT: ClassVar[str] = "The statement has {count} words, over the limit of {limit}."
    LENGTH_SPLIT_OPTION: ClassVar[str] = "Split it into shorter statements"
    LENGTH_SHORTEN_OPTION: ClassVar[str] = "Shorten it"
    VAGUE_TEXT: ClassVar[str] = '"{word}" is vague.'
    VAGUE_MEASURE_OPTION: ClassVar[str] = 'Replace "{word}" with a measure'
    VAGUE_GLOSSARY_OPTION: ClassVar[str] = 'Add "{word}" to the glossary'
    WORDS_SEPARATOR: ClassVar[str] = ", "
    HEADINGS_SEPARATOR: ClassVar[str] = " or "

    def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            catalog(Optional[WordingCatalog]): The settings, read from ``app.yaml`` on the first call when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.catalog = catalog
        self.reader = SpecStatementReader()

    ############################
    # Internal Helpers Methods #
    ############################

    def _options(self, labels: List[str]) -> List[ClarificationOption]:
        """Build the options of a finding from their labels.

        Args:
            labels (List[str]): The labels, the recommended one first.

        Returns:
            List[ClarificationOption]: One option per label, none holding an edit.
        """
        return [ClarificationOption(label=label) for label in labels]

    def _heading_text(self, heading: str) -> str:
        """Strip the marks and spaces of a heading.

        Args:
            heading (str): The heading as written.

        Returns:
            str: The heading text.
        """
        return heading.strip("# \t")

    def _requirement_findings(self, document: SpecDocument, settings: WordingCatalog) -> List[ClarificationFinding]:
        """Ask about the requirement words and the scenario of a requirement page.

        Args:
            document (SpecDocument): The page, known to be a requirement.
            settings (WordingCatalog): The settings.

        Returns:
            List[ClarificationFinding]: The findings about the requirement words and the scenario.
        """
        found: List[ClarificationFinding] = []
        sections = document.sections()
        statement = [
            (line, body)
            for line, heading, body in sections
            if self._heading_text(heading).lower() == settings.statement_heading.lower()
        ]
        if statement:
            line, body = statement[0]
            words = settings.requirement_words
            used = any(re.search(rf"\b{re.escape(word)}\b", body, re.IGNORECASE) for word in words)
            if not used:
                first = [(line + 1 + index) for index, text in enumerate(body.split("\n")) if text.strip()]
                labels = [self.WORDS_OPTION.format(word=word) for word in words]
                if len(labels) == 1:
                    labels.append(self.OPEN_QUESTION_OPTION)
                text = self.WORDS_TEXT.format(words=self.WORDS_SEPARATOR.join(words))
                found.append(self._clarification(document, first[0] if first else line, text, self._options(labels)))
        headings = [heading.lower() for heading in settings.scenario_headings]
        scenarios = [
            (line, body) for line, heading, body in sections if self._heading_text(heading).lower() in headings
        ]
        filled = [body for _, body in scenarios if body.strip() and body.strip() not in settings.empty_bodies]
        if not filled:
            line = scenarios[0][0] if scenarios else (statement[0][0] if statement else 1)
            joined = self.HEADINGS_SEPARATOR.join(settings.scenario_headings)
            labels = [self.SCENARIO_ADD_OPTION.format(headings=joined), self.SCENARIO_LINK_OPTION]
            text = self.SCENARIO_TEXT.format(headings=joined)
            found.append(self._clarification(document, line, text, self._options(labels)))
        self.logger.debug("Asked %d requirement questions of %s.", len(found), document.relative)
        return found

    def _word_findings(self, document: SpecDocument, settings: WordingCatalog) -> List[ClarificationFinding]:
        """Ask about the placeholders and the vague words of a page.

        Args:
            document (SpecDocument): The page.
            settings (WordingCatalog): The settings.

        Returns:
            List[ClarificationFinding]: One finding per line and per word.
        """
        found: List[ClarificationFinding] = []
        for word in settings.placeholders:
            pattern = r"(?<![\w-])" + re.escape(word) + r"(?![\w-])"
            labels = [self.PLACEHOLDER_OPTION.format(word=word), self.OPEN_QUESTION_OPTION]
            for line in sorted({number for number, _ in document.matches(pattern)}):
                text = self.PLACEHOLDER_TEXT.format(word=word)
                found.append(self._clarification(document, line, text, self._options(labels)))
        for word in settings.vague_words:
            pattern = r"(?i)(?<![\w-])" + re.escape(word) + r"(?![\w-])"
            labels = [self.VAGUE_MEASURE_OPTION.format(word=word), self.VAGUE_GLOSSARY_OPTION.format(word=word)]
            for line in sorted({number for number, _ in document.matches(pattern)}):
                text = self.VAGUE_TEXT.format(word=word)
                found.append(self._clarification(document, line, text, self._options(labels)))
        self.logger.debug("Asked %d word questions of %s.", len(found), document.relative)
        return found

    def _length_findings(self, document: SpecDocument, settings: WordingCatalog) -> List[ClarificationFinding]:
        """Ask about the statements of a page that are too long.

        Args:
            document (SpecDocument): The page.
            settings (WordingCatalog): The settings.

        Returns:
            List[ClarificationFinding]: One finding per statement over the limit.
        """
        found: List[ClarificationFinding] = []
        limit = settings.statement_length_words
        labels = [self.LENGTH_SPLIT_OPTION, self.LENGTH_SHORTEN_OPTION]
        for line, statement in self.reader.statements(document):
            count = self.reader.words(statement)
            if count > limit:
                text = self.LENGTH_TEXT.format(count=count, limit=limit)
                found.append(self._clarification(document, line, text, self._options(labels)))
        self.logger.debug("Asked %d length questions of %s.", len(found), document.relative)
        return found

    def _is_requirement(self, tree: SpecTree, document: SpecDocument, settings: WordingCatalog) -> bool:
        """Tell whether a page is of a requirement kind.

        Args:
            tree (SpecTree): The parsed specifications.
            document (SpecDocument): The page.
            settings (WordingCatalog): The settings.

        Returns:
            bool: ``True`` when the code of the page's kind is a requirement kind.
        """
        kind = tree.kind_of(document)
        requirement = kind is not None and kind.code in settings.requirement_kinds
        self.logger.debug("The page %s is a requirement: %s.", document.relative, requirement)
        return requirement

    def _order(self, finding: ClarificationFinding) -> Tuple[str, int, str]:
        """Give the sort key of a finding.

        Args:
            finding (ClarificationFinding): The finding.

        Returns:
            Tuple[str, int, str]: The page, the line and the text.

        Notes:
            - Runs for every event: the count of findings is logged by ``questions``.
        """
        return (finding.page, finding.line, finding.finding)

    ############################
    # Publicly Exposed Methods #
    ############################

    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Find the wording of the pages that needs a decision.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The configuration of the project, not read.

        Returns:
            List[ClarificationFinding]: The findings sorted by page, line and text, each with its options.

        Raises:
            SEWordingCatalogUnreadable: If no catalogue was given and the shipped section cannot be read.

        Notes:
            - **It never writes a file** (BR-F4-08).
        """
        if self.catalog is None:
            self.catalog = WordingCatalogSection().catalog()
        catalog = self.catalog
        found: List[ClarificationFinding] = []
        for document in tree.pages():
            page: List[ClarificationFinding] = []
            if self._is_requirement(tree, document, catalog):
                page.extend(self._requirement_findings(document, catalog))
            page.extend(self._word_findings(document, catalog))
            page.extend(self._length_findings(document, catalog))
            self.logger.debug("Found %d wording questions on %s.", len(page), document.relative)
            found.extend(page)
        found.sort(key=self._order)
        self.logger.info("Found %d wording questions.", len(found))
        return found
