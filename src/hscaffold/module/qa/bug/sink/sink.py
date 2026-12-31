from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from typing import ClassVar, List, Mapping, Optional

# First-party imports
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.filing.enums import SinkKind


class BugSink(ABC):
    """Where a finding is filed, written only by its two subclasses (BR-F8-05).

    Attributes:
        KIND (ClassVar[SinkKind]): The kind of the sink, set by each subclass.
    """

    KIND: ClassVar[SinkKind]

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def describe(self) -> str:
        """Give the name the report shows.

        Returns:
            str: The name of the sink.
        """

    @abstractmethod
    async def check(self) -> None:
        """Check that the sink can file, before anything is filed."""

    @abstractmethod
    async def closed(self, remote: str) -> bool:
        """Tell whether the team closed an item.

        Args:
            remote (str): The reference the sink gave when it filed the item.

        Returns:
            bool: ``True`` when the item is closed.
        """

    @abstractmethod
    async def file(
        self, report: BugReport, title: str, body: str, labels: List[str], attachments: Mapping[str, str]
    ) -> Optional[str]:
        """File one item.

        Args:
            report (BugReport): The report of the finding.
            title (str): The redacted title.
            body (str): The redacted body.
            labels (List[str]): The labels.
            attachments (Mapping[str, str]): The redacted text of each attachment, by file name.

        Returns:
            Optional[str]: The reference of the item, or ``None`` when it was not filed.
        """
