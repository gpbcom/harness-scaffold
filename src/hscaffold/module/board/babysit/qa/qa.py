from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict


class RoundQa(ABC):
    """The QA part of a fix round (UC-F6-09, step 7, BR-F6-09).

    Attributes:
        logger (Logger): The logger of the QA part.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the QA part.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def verdict(self, config: HarnessConfig, watch: PullRequestWatch, ticket_id: str) -> CommitVerdict:
        """Judge the fix of a round.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            watch (PullRequestWatch): The watched pull request of the round.
            ticket_id (str): The ticket of the pull request.

        Returns:
            CommitVerdict: The verdict of BR-F6-09.
        """
