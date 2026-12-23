from __future__ import annotations

# Standard library imports
import asyncio
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Optional, Tuple, Union

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostNotFoundError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.module.ticket.finish.exception import SETicketFinishPullRequestFailed, SETicketFinishPushFailed


class FinishPublish:
    """Push the branch of a finished ticket and open its pull request through the Git host adapter.

    Attributes:
        FETCH (ClassVar[Tuple[str, ...]]): The Git arguments of the fetch made before the second push.
        HAND_ACTION (ClassVar[str]): The action that says how to open the pull request by hand.
        root (Path): The checkout that holds the branch.
        host (GitHostAdapter): The Git host adapter.
        git (GitProcess): The process that runs Git.
        logger (Logger): The logger of the publication.

    Notes:
        - Every host call runs in a thread, since some adapters start an event loop of their own.
        - **Nothing here merges a pull request**: merging is reserved to a person.
    """

    FETCH: ClassVar[Tuple[str, ...]] = ("fetch", "--prune", "origin")
    HAND_ACTION: ClassVar[str] = "Open a pull request from {branch} to {base} on the Git host by hand."

    def __init__(
        self, root: Path, host: GitHostAdapter, git: Optional[GitProcess] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the publication of one checkout.

        Args:
            root (Path): The checkout that holds the branch.
            host (GitHostAdapter): The Git host adapter.
            git (Optional[GitProcess]): The process that runs Git, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.root = root
        self.host = host
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _push_failed(self, branch: str, reason: str, action: str) -> SETicketFinishPushFailed:
        """Build the error of a failed push, which quotes nothing the host or Git said.

        Args:
            branch (str): The branch that was not pushed.
            reason (str): The name of what failed, never its message.
            action (str): The action of the failure.

        Returns:
            SETicketFinishPushFailed: The error to raise.
        """
        self.logger.debug("Building the push error of %s: %s.", branch, reason)
        return SETicketFinishPushFailed(
            f"The push of {branch} failed: {reason}.",
            action,
        )

    def _pull_request_failed(self, branch: str, base: str, reason: str) -> SETicketFinishPullRequestFailed:
        """Build the error of a pull request the host did not open.

        Args:
            branch (str): The head branch.
            base (str): The base branch.
            reason (str): The name of what failed, never its message.

        Returns:
            SETicketFinishPullRequestFailed: The error to raise.
        """
        self.logger.debug("Building the pull request error of %s: %s.", branch, reason)
        return SETicketFinishPullRequestFailed(
            f"The Git host opened no pull request for {branch}: {reason}.",
            self.HAND_ACTION.format(branch=branch, base=base),
        )

    async def _push_once(self, branch: str) -> Union[GitBranch, Degradation]:
        """Push the branch once through the host.

        Args:
            branch (str): The branch to push.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch, or the degradation.
        """
        self.logger.debug("Pushing %s through the Git host.", branch)
        return await asyncio.to_thread(self.host.push_branch, branch)

    async def _retry_push(self, branch: str) -> Union[GitBranch, Degradation]:
        """Fetch, then push the branch one more time.

        Args:
            branch (str): The branch to push.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch, or the degradation.

        Notes:
            - A failed fetch is only a warning: the second push says whether the branch can be pushed.
        """
        try:
            await self.git.call(list(self.FETCH), self.root)
        except SEGitError as error:
            self.logger.warning("The fetch before the second push failed: %s.", type(error).__name__)
        return await self._push_once(branch)

    async def _decorate(self, number: int, step: str, call: Callable[[], Optional[Degradation]]) -> None:
        """Make one best-effort call on an open pull request.

        Args:
            number (int): The number of the pull request.
            step (str): What the call does, for the log.
            call (Callable[[], Optional[Degradation]]): The host call.
        """
        try:
            degradation = await asyncio.to_thread(call)
        except SEGitHostError as error:
            self.logger.warning("Could not %s on pull request %d: %s.", step, number, type(error).__name__)
            return
        if degradation is not None:
            self.logger.warning("Could not %s on pull request %d: %s", step, number, degradation.instead)
            return
        self.logger.info("Did %s on pull request %d.", step, number)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def push(self, branch: str) -> None:
        """Push the branch, and once more after a fetch when the first push fails.

        Args:
            branch (str): The branch to push.

        Raises:
            SETicketFinishPushFailed: When the host cannot push, or the push fails twice.
            SEGitHostReservedError: When the branch is a long-lived one.
        """
        try:
            try:
                pushed = await self._push_once(branch)
            except (SEGitHostRefusedError, SEGitHostUnreachableError, SEGitError) as error:
                self.logger.warning("The push of %s failed, fetching: %s.", branch, type(error).__name__)
                pushed = await self._retry_push(branch)
        except (
            SEGitHostNotFoundError,
            SEGitHostRateLimitedError,
            SEGitHostRefusedError,
            SEGitHostUnauthorizedError,
            SEGitHostUnreachableError,
            SEGitError,
        ) as error:
            self.logger.error("The push of %s failed: %s.", branch, type(error).__name__)
            raise self._push_failed(branch, type(error).__name__, error.action) from error
        if isinstance(pushed, Degradation):
            self.logger.error("The Git host cannot push %s: %s", branch, pushed.reason)
            raise self._push_failed(branch, "the Git host cannot push it", pushed.instead)
        self.logger.info("Pushed %s.", branch)

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, label: Optional[str]
    ) -> Optional[PullRequest]:
        """Give the pull request of the branch, opening, labelling and setting it to automerge when there is none.

        Args:
            branch (str): The head branch.
            base (str): The base branch.
            title (str): The title.
            body (str): The description.
            label (Optional[str]): The label to put on a new pull request, none when ``None``.

        Returns:
            Optional[PullRequest]: The pull request, or ``None`` when the host has no pull requests.

        Raises:
            SETicketFinishPullRequestFailed: When the host fails to find or to open the pull request.
        """
        try:
            found = await asyncio.to_thread(self.host.find_pull_request, branch)
            if isinstance(found, PullRequest):
                self.logger.info("Pull request %d of %s already exists.", found.number, branch)
                return found
            if found is None:
                found = await asyncio.to_thread(self.host.open_pull_request, branch, base, title, body)
        except SEGitHostError as error:
            self.logger.error("No pull request was opened for %s: %s.", branch, type(error).__name__)
            raise self._pull_request_failed(branch, base, type(error).__name__) from error
        if isinstance(found, Degradation):
            self.logger.info("The Git host has no pull request for %s.", branch)
            return None
        self.logger.info("Opened pull request %d for %s.", found.number, branch)
        if label:
            await self._decorate(found.number, "label", partial(self.host.label_pull_request, found.number, label))
        await self._decorate(found.number, "enable automerge", partial(self.host.enable_automerge, found.number))
        return found
