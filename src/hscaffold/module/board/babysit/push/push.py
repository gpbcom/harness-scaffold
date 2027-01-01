from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.babysit.exception import (
    SEBabysitBranchMoved,
    SEBabysitPullRequestClosed,
    SEBabysitPushFailed,
)
from hscaffold.module.ticket.finish.fixup.factory.factory import TicketFixupFactory


class RoundPush:
    """The push of the fix of one round, under the lease the round read (UC-F6-09).

    Attributes:
        SUBJECT (ClassVar[str]): The subject of the fix-up commit of a round.
        root (Path): The main checkout.
        host (GitHostAdapter): The Git host adapter.
        console (Optional[TerminalConsole]): The console the fix-up prints through.
        logger (Logger): The logger of the class.

    Notes:
        - **Nothing is pushed** when the pull request cannot be read, is merged or closed, or its head has moved.
        - The pull request is never merged here.
    """

    SUBJECT: ClassVar[str] = "Fix the review comments of {round}"

    def __init__(
        self,
        root: Path,
        host: GitHostAdapter,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the push.

        Args:
            root (Path): The main checkout.
            host (GitHostAdapter): The Git host adapter.
            console (Optional[TerminalConsole]): The console of the fix-up, its own when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.host = host
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _require_lease(self, watch: PullRequestWatch) -> None:
        """Refuse a pull request that cannot take the fix of the round.

        Args:
            watch (PullRequestWatch): The pull request as the round read it, its head being the lease.

        Raises:
            SEBabysitPushFailed: When the host does not give the pull request.
            SEBabysitPullRequestClosed: When the pull request is merged or closed.
            SEBabysitBranchMoved: When the head is not the one the round read, or either is unknown.
        """
        try:
            pull = await self.host.get_pull_request(watch.number)
        except SEGitHostError as error:
            self.logger.error("Reading pull request %d failed: %s.", watch.number, type(error).__name__)
            raise SEBabysitPushFailed(
                f"The pull request {watch.number} cannot be read, so nothing is pushed.",
                "Check the access to the Git host, then run the round again.",
            ) from error
        if isinstance(pull, Degradation):
            self.logger.error("The host does not give pull request %d.", watch.number)
            raise SEBabysitPushFailed(
                f"The pull request {watch.number} cannot be read, so nothing is pushed.",
                pull.instead,
            )
        if pull.state != PullRequestState.OPEN:
            self.logger.error("The pull request %d is %s.", watch.number, pull.state.value)
            raise SEBabysitPullRequestClosed(
                f"The pull request {watch.number} is {pull.state.value}, so nothing is pushed.",
                "Carry the fix to a new pull request.",
            )
        if watch.head_sha is None or pull.head_commit != watch.head_sha:
            self.logger.error("The head of pull request %d has moved.", watch.number)
            raise SEBabysitBranchMoved(
                f"The branch of pull request {watch.number} moved since the round read it, so nothing is pushed.",
                "Run the round again on the new head.",
            )
        self.logger.debug("Pull request %d still holds its lease.", watch.number)

    ############################
    # Publicly Exposed Methods #
    ############################

    def subject(self, round_id: str) -> str:
        """Give the subject of the fix-up commit of a round.

        Args:
            round_id (str): The id of the round.

        Returns:
            str: The subject.
        """
        return self.SUBJECT.format(round=round_id)

    async def commit_and_push(self, ticket_id: str, subject: str, paths: Sequence[str]) -> str:
        """Commit the named paths as a fix-up of the ticket and push it.

        Args:
            ticket_id (str): The ticket.
            subject (str): What the fix-up fixes.
            paths (Sequence[str]): The paths to commit.

        Returns:
            str: The sha of the fix-up commit.

        Raises:
            SEBabysitPushFailed: When the fix-up ends with no commit.

        Notes:
            - The errors of the fix-up itself are raised as they are.
        """
        fixup = TicketFixupFactory(self.root, ticket_id, subject, paths, console=self.console, host=self.host).create()
        await fixup.execute()
        if fixup.commit is None:
            self.logger.error("The fix-up of %s ended with no commit.", ticket_id)
            raise SEBabysitPushFailed(
                f"The fix-up of {ticket_id} ended with no commit.",
                "Read what the fix-up printed, then run the round again.",
            )
        self.logger.info("Pushed the fix of a round of %s.", ticket_id)
        return fixup.commit

    async def push(self, watch: PullRequestWatch, ticket_id: str, round_id: str, paths: Sequence[str]) -> str:
        """Push the fix of a round, only when the pull request still holds what the round read.

        Args:
            watch (PullRequestWatch): The pull request as the round read it, its head being the lease.
            ticket_id (str): The ticket.
            round_id (str): The id of the round.
            paths (Sequence[str]): The paths to commit.

        Returns:
            str: The sha of the fix-up commit.

        Raises:
            SEBabysitPushFailed: When the pull request cannot be read, or no commit is made.
            SEBabysitPullRequestClosed: When the pull request is merged or closed.
            SEBabysitBranchMoved: When the branch moved since the round read it.
        """
        await self._require_lease(watch)
        commit = await self.commit_and_push(ticket_id, self.subject(round_id), paths)
        self.logger.info("Pushed the fix of pull request %d.", watch.number)
        return commit
