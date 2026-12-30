from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from typing import List

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.pull.line.line import PullRequestLine


class PullRequestSource(ABC):
    """What the progress report reads of the pull requests of the tickets."""

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def read(self) -> List[PullRequestLine]:
        """Read the line of each ticket's pull request.

        Returns:
            List[PullRequestLine]: The lines, one for each pull request.

        Raises:
            SEProgressSourceError: When the host cannot be read.
        """
