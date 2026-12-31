from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, List, NoReturn, Optional

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.module.board.watch.exception import SEWatchHostUnreachable


class HostReading:
    """The reads the board watch makes of the Git host, and nothing else (UC-F6-08, steps 2 and 3).

    Attributes:
        ACTION (ClassVar[str]): What to do when the host does not answer.
        host (GitHostAdapter): The adapter of the Git host.
        logger (Logger): The logger of the reader.

    Notes:
        - The approvals are asked for when the pull request itself gives neither an approval nor a review decision,
          since not every host puts them in it.
        - A degraded answer is raised as ``SEWatchHostUnreachable``; the errors of the adapter are left as they are.
        - **No title and no body is ever logged.**
    """

    ACTION: ClassVar[str] = "Run the command again later."

    def __init__(self, host: GitHostAdapter, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            host (GitHostAdapter): The adapter of the Git host.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.host = host
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, degradation: Degradation) -> NoReturn:
        """Raise the error of an unreachable host for a degraded answer.

        Args:
            degradation (Degradation): The answer of the adapter.

        Raises:
            SEWatchHostUnreachable: Always.
        """
        self.logger.error("The host degraded %s.", degradation.operation)
        raise SEWatchHostUnreachable(degradation.reason, self.ACTION)

    async def _approved(self, pull: PullRequest) -> PullRequest:
        """Give a pull request with its approvals.

        Args:
            pull (PullRequest): The pull request as the host gives it.

        Returns:
            PullRequest: The same one when it has an approval or a review decision, else one with the approvals read.

        Raises:
            SEWatchHostUnreachable: If the host gives a degraded answer.
            SEGitHostError: If the host cannot be read.
        """
        if pull.approvals or pull.review_state is not ReviewState.NONE:
            self.logger.debug("The pull request %d already gives its review.", pull.number)
            return pull
        approvals = await self.host.approvals(pull.number)
        if isinstance(approvals, Degradation):
            self._refuse(approvals)
        self.logger.debug("Read %d approvals of the pull request %d.", len(approvals), pull.number)
        return pull.model_copy(update={"approvals": approvals})

    ############################
    # Publicly Exposed Methods #
    ############################

    async def login(self) -> str:
        """Read the account the engine reads the host with.

        Returns:
            str: Its login.

        Raises:
            SEWatchHostUnreachable: If the host gives a degraded answer.
            SEGitHostError: If the host cannot be read.
        """
        account = await self.host.current_account()
        if isinstance(account, Degradation):
            self._refuse(account)
        self.logger.debug("Read the current account of the host.")
        return account.login

    async def pulls(self) -> List[PullRequest]:
        """Read every open pull request in full.

        Returns:
            List[PullRequest]: The pull requests, sorted by number.

        Raises:
            SEWatchHostUnreachable: If the host gives a degraded answer.
            SEGitHostError: If the host cannot be read.
        """
        listed = await self.host.list_pull_requests(PullRequestState.OPEN)
        if isinstance(listed, Degradation):
            self._refuse(listed)
        found: List[PullRequest] = []
        for number in sorted(pull.number for pull in listed):
            pull = await self.host.get_pull_request(number)
            if isinstance(pull, Degradation):
                self._refuse(pull)
            found.append(await self._approved(pull))
        self.logger.info("Read %d open pull requests.", len(found))
        return found

    async def comments(self, number: int, since: Optional[datetime]) -> List[ReviewComment]:
        """Read the comments of a pull request.

        Args:
            number (int): The number of the pull request.
            since (Optional[datetime]): Only the comments posted or changed since, every one when ``None``.

        Returns:
            List[ReviewComment]: The comments.

        Raises:
            SEWatchHostUnreachable: If the host gives a degraded answer.
            SEGitHostError: If the host cannot be read.
        """
        comments = await self.host.review_comments(number, since=since)
        if isinstance(comments, Degradation):
            self._refuse(comments)
        self.logger.info("Read %d comments of the pull request %d.", len(comments), number)
        return comments
