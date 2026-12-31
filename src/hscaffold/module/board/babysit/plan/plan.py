from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.enums import RoundGate
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.plan.writer.writer import FixPlanWriter
from hscaffold.module.board.watch.diff.diff import PullRequestFiles
from hscaffold.module.board.watch.exception import SEWatchRoundHeld
from hscaffold.module.board.watch.fix.fix import FixRoundGate
from hscaffold.module.ticket.exception import SETicketError


class FixPlanGate(FixRoundGate):
    """Opens a fix round by writing its plan, which waits for the person's approval (UC-F6-09, steps 1 and 2).

    Attributes:
        ROUND_ID (ClassVar[str]): The id of a round: the ticket, then the time of the read.
        ACTION (ClassVar[str]): What to do when a round is held.
        root (Path): The project root.
        host (GitHostAdapter): The Git host, only read.
        writer (FixPlanWriter): Writes the tasks into the plan.
        logger (Logger): The logger of the gate.
    """

    ROUND_ID: ClassVar[str] = "{ticket}-r{read_at:%Y%m%d%H%M%S}"
    ACTION: ClassVar[str] = "Handle the comments by hand."

    def __init__(
        self,
        root: Path,
        host: GitHostAdapter,
        writer: Optional[FixPlanWriter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            root (Path): The project root.
            host (GitHostAdapter): The Git host.
            writer (Optional[FixPlanWriter]): The writer of the plan, one of ``root`` when ``None``.
            logger (Optional[Logger]): The logger of the gate.
        """
        super().__init__()
        self.root = root
        self.host = host
        self.writer = writer if writer else FixPlanWriter(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _comments(self, number: int, ids: Sequence[str]) -> List[ReviewComment]:
        """Read the comments of a pull request that a round fixes.

        Args:
            number (int): The number of the pull request.
            ids (Sequence[str]): The ids of the comments.

        Returns:
            List[ReviewComment]: The comments, in the order of the ids.

        Raises:
            SEWatchRoundHeld: If the host cannot give every one of them.
        """
        try:
            read = await self.host.review_comments(number)
        except SEGitHostError as error:
            self.logger.error("Held the fix round: %s", error.cause)
            raise SEWatchRoundHeld(error.cause, self.ACTION) from error
        if isinstance(read, Degradation):
            self.logger.error("Held the fix round: %s", read.reason)
            raise SEWatchRoundHeld(read.reason, self.ACTION)
        by_id = {comment.id: comment for comment in read}
        if any(comment_id not in by_id for comment_id in ids):
            cause = f"A comment of pull request {number} cannot be read again."
            self.logger.error("Held the fix round: %s", cause)
            raise SEWatchRoundHeld(cause, self.ACTION)
        self.logger.debug("Read %d comments of pull request %d.", len(ids), number)
        return [by_id[comment_id] for comment_id in ids]

    ############################
    # Publicly Exposed Methods #
    ############################

    async def open_round(self, watch: PullRequestWatch, comments: Sequence[str]) -> FixRound:
        """Write the fix plan of these comments and return the round at ``plan-approval``.

        Args:
            watch (PullRequestWatch): The watched pull request.
            comments (Sequence[str]): The ids of the comments to fix.

        Returns:
            FixRound: The round, named after the ticket and the time of the read.

        Raises:
            SEWatchRoundHeld: If there is no ticket or comment, the host or the diff cannot be read, or the plan is
                refused.
        """
        if watch.ticket is None or not comments:
            cause = f"Pull request {watch.number} has no ticket or no comment to fix."
            self.logger.error("Held the fix round: %s", cause)
            raise SEWatchRoundHeld(cause, self.ACTION)
        opened = FixRound(
            id=self.ROUND_ID.format(ticket=watch.ticket, read_at=watch.read_at),
            comments=list(comments),
            gate=RoundGate.PLAN_APPROVAL,
        )
        read = await self._comments(watch.number, opened.comments)
        files = await PullRequestFiles(self.root).changed(watch.base, watch.head_sha)
        if files is None:
            cause = f"The files of pull request {watch.number} cannot be read."
            self.logger.error("Held the fix round: %s", cause)
            raise SEWatchRoundHeld(cause, self.ACTION)
        try:
            self.writer.write(watch.ticket, opened.id, read, files)
        except (SEGraphError, SETicketError) as error:
            self.logger.error("Held the fix round: %s", error.cause)
            raise SEWatchRoundHeld(error.cause, self.ACTION) from error
        self.logger.info("Opened the fix round %s for %d comments.", opened.id, len(opened.comments))
        return opened
