from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.spec.check.structure.structure import StructuralCheck
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SpecFlowchartCheck(StructuralCheck):
    """Check that every use case and every flow has its flowchart and its sequence diagram (BR-F4-07, D29).

    Attributes:
        NAME (ClassVar[SpecCheckName]): The name of the check.
        KINDS (ClassVar[Tuple[str, ...]]): The codes of the kinds that need both diagrams.
        FLOWCHART (ClassVar[str]): The heading of the flowchart section.
        SEQUENCE (ClassVar[str]): The heading of the sequence diagram section.
        FLOWCHART_OPENINGS (ClassVar[Tuple[str, ...]]): The first lines a flowchart may start with.
        SEQUENCE_OPENING (ClassVar[str]): The first line of a sequence diagram.
        FLOWCHART_MESSAGE (ClassVar[str]): The message of a missing flowchart.
        SEQUENCE_MESSAGE (ClassVar[str]): The message of a missing sequence diagram.
        heading (DocumentHeading): The comparer of headings by their words.
        logger (Logger): The logger of the check.
    """

    NAME: ClassVar[SpecCheckName] = SpecCheckName.FLOWCHARTS
    KINDS: ClassVar[Tuple[str, ...]] = ("uc", "fl")
    FLOWCHART = "## Flowchart"
    SEQUENCE = "## Sequence diagram"
    FLOWCHART_OPENINGS: ClassVar[Tuple[str, ...]] = ("flowchart TD", "flowchart LR")
    SEQUENCE_OPENING: ClassVar[str] = "sequenceDiagram"
    FLOWCHART_MESSAGE: ClassVar[str] = (
        'No mermaid flowchart under "## Flowchart". '  # noqa: E501
        'Every use case and every flow needs one, starting "flowchart TD" or "flowchart LR".'
    )
    SEQUENCE_MESSAGE: ClassVar[str] = (
        'No mermaid sequenceDiagram under "## Sequence diagram". '  # noqa: E501
        "Every use case and every flow needs one."
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.heading = DocumentHeading()

    ############################
    # Internal Helpers Methods #
    ############################

    def _written(self, document: SpecDocument, heading: str) -> str:
        """Find the heading of a section as the page writes it.

        Args:
            document (SpecDocument): The page.
            heading (str): The heading by its words, such as ``## Flowchart``.

        Returns:
            str: The page's heading with the same words, or ``heading`` itself when the page has none.
        """
        for _, title, _ in document.sections():
            if self.heading.same(title, heading):
                return title
        self.logger.debug("The page %s has no %s section as written.", document.relative, heading)
        return heading

    def _line_of(self, document: SpecDocument, heading: str) -> int:
        """Find the line of a section heading.

        Args:
            document (SpecDocument): The page.
            heading (str): The heading by its words.

        Returns:
            int: The line of the heading, or the line of the title when the page has no such section.
        """
        for line, title, _ in document.sections():
            if self.heading.same(title, heading):
                return line
        self.logger.debug("The page %s has no %s section.", document.relative, heading)
        return document.title_line

    def _has_flowchart(self, document: SpecDocument) -> bool:
        """Tell whether a page holds a proper flowchart.

        Args:
            document (SpecDocument): The page.

        Returns:
            bool: ``True`` when a block of the section opens with a flowchart keyword and has another line.
        """
        return any(
            len(block) > 1 and block[0].split()[:2] in [opening.split() for opening in self.FLOWCHART_OPENINGS]
            for block in document.diagrams(self._written(document, self.FLOWCHART))
        )

    def _has_sequence(self, document: SpecDocument) -> bool:
        """Tell whether a page holds a proper sequence diagram.

        Args:
            document (SpecDocument): The page.

        Returns:
            bool: ``True`` when a block of the section opens with ``sequenceDiagram`` and has another line.
        """
        return any(
            len(block) > 1 and block[0].split()[:1] == [self.SEQUENCE_OPENING]
            for block in document.diagrams(self._written(document, self.SEQUENCE))
        )

    def _page(self, document: SpecDocument) -> List[SpecFinding]:
        """Check one use case or flow.

        Args:
            document (SpecDocument): The page.

        Returns:
            List[SpecFinding]: The findings of the page, in line order.
        """
        findings: List[SpecFinding] = []
        if not self._has_flowchart(document):
            findings.append(self._finding(document, self._line_of(document, self.FLOWCHART), self.FLOWCHART_MESSAGE))
        if not self._has_sequence(document):
            findings.append(self._finding(document, self._line_of(document, self.SEQUENCE), self.SEQUENCE_MESSAGE))
        self.logger.debug("The page %s has %d diagram findings.", document.relative, len(findings))
        return sorted(findings, key=lambda finding: finding.line)

    ############################
    # Publicly Exposed Methods #
    ############################

    def check(self, tree: SpecTree) -> List[SpecFinding]:
        """Check the diagrams of every use case and every flow of a tree.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[SpecFinding]: One finding per missing diagram, in page then line order.
        """
        findings: List[SpecFinding] = []
        for document in tree.pages():
            kind = tree.kind_of(document)
            if kind is not None and kind.code in self.KINDS:
                findings.extend(self._page(document))
        self.logger.info("Found %d flowchart problems.", len(findings))
        return findings
