from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class SemanticCheck(ABC):
    """The base of a check that reads the specifications for what is unclear, and asks instead of deciding.

    Attributes:
        NAME (ClassVar[ClarificationCheck]): The name of the check, set by each subclass.
        logger (Logger): The logger of the check.

    Notes:
        - **A semantic check only proposes options: it never changes a page or the behaviour
          the pages state** (BR-F4-08).
        - It raises nothing to ``spec check``: ``SpecClarification`` runs it and passes it over when it fails.
    """

    NAME: ClassVar[ClarificationCheck]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _clarification(
        self, document: SpecDocument, line: int, finding: str, options: Sequence[ClarificationOption]
    ) -> ClarificationFinding:
        """Build one finding of this check about a line of a page.

        Args:
            document (SpecDocument): The page the finding is about.
            line (int): The line of the page, from 1.
            finding (str): What looks unclear, on one line.
            options (Sequence[ClarificationOption]): The answers proposed, the recommended one first.

        Returns:
            ClarificationFinding: The finding, with the relative path of the page and the name of this check.

        Notes:
            - Runs for every event: the findings are counted and logged by the flow that gathers them.
        """
        return ClarificationFinding(
            check=self.NAME, page=document.relative, line=line, finding=finding, options=list(options)
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]:
        """Find what is unclear in the pages of a tree.

        Args:
            tree (SpecTree): The parsed specifications.
            config (HarnessConfig): The configuration of the project.

        Returns:
            List[ClarificationFinding]: The findings, each with its options.
        """
