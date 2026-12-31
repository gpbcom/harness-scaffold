from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import Optional, Sequence

# First-party imports
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch


class FixRoundGate(ABC):
    """Opens the fix round of a watched pull request.

    Attributes:
        logger (Logger): Logger of the gate.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the gate.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def open_round(self, watch: PullRequestWatch, comments: Sequence[str]) -> FixRound:
        """Open the fix round of these comments and return it at its first gate.

        Args:
            watch (PullRequestWatch): The watched pull request.
            comments (Sequence[str]): The ids of the comments to fix.

        Returns:
            FixRound: The round, at its first gate.

        Raises:
            SEWatchRoundHeld: If the start rule refuses the round.
        """
