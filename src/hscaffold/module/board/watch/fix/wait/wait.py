from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional, Sequence

# First-party imports
from hscaffold.model.module.board.watch.enums import RoundGate
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.watch.exception import SEWatchRoundHeld
from hscaffold.module.board.watch.fix.fix import FixRoundGate


class PlanApprovalGate(FixRoundGate):
    """Records a fix round that waits for the approval of its plan.

    Attributes:
        logger (Logger): Logger of the gate.

    Notes:
        - It writes no file and starts nothing.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the gate.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def open_round(self, watch: PullRequestWatch, comments: Sequence[str]) -> FixRound:
        """Open a round that waits at ``plan-approval``.

        Args:
            watch (PullRequestWatch): The watched pull request.
            comments (Sequence[str]): The ids of the comments to fix.

        Returns:
            FixRound: The round, named after the ticket and the time of the read.

        Raises:
            SEWatchRoundHeld: If the pull request delivers no ticket, or there is no comment.
        """
        if watch.ticket is None or not comments:
            self.logger.error("No fix round can be opened for the pull request %d.", watch.number)
            raise SEWatchRoundHeld(
                f"Pull request {watch.number} has no ticket or no comment to fix.",
                "Handle its comments by hand.",
            )
        opened = FixRound(
            id=f"{watch.ticket}-r{watch.read_at:%Y%m%d%H%M%S}",
            comments=list(comments),
            gate=RoundGate.PLAN_APPROVAL,
        )
        self.logger.info("Opened the fix round %s for %d comments.", opened.id, len(opened.comments))
        return opened
