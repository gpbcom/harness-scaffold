from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class StructuralCheck(ABC):
    """The base of a check that reads the parsed pages of the specifications tree.

    Attributes:
        NAME (ClassVar[SpecCheckName]): The name of the check, set by each subclass.
        logger (Logger): The logger of the check.
    """

    NAME: ClassVar[SpecCheckName]

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _finding(self, document: SpecDocument, line: int, message: str) -> SpecFinding:
        """Build one finding of this check about a line of a page.

        Args:
            document (SpecDocument): The page the finding is about.
            line (int): The line of the page, from 1.
            message (str): What is wrong, on one line.

        Returns:
            SpecFinding: The finding, with the relative path of the page and the name of this check.

        Notes:
            - Runs for every event: the findings are counted and logged by the report that gathers them.
        """
        return SpecFinding(page=document.relative, line=line, check=self.NAME, message=message)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def check(self, tree: SpecTree) -> List[SpecFinding]:
        """Check every page of a tree.

        Args:
            tree (SpecTree): The parsed specifications.

        Returns:
            List[SpecFinding]: The problems found, in the order of the pages and of their lines.
        """
