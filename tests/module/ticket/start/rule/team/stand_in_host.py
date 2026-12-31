from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet, List, Optional, Union

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostUnreachableError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from tests.module.ticket.assignee.host.stand_in_host import StandInHost


class StandInGitHost(StandInHost):
    """A Git host that serves a settable list of pull requests.

    Attributes:
        CAPABILITIES (ClassVar[FrozenSet[GitHostCapability]]): ``PULL_REQUESTS``.
        pull_requests (List[PullRequest]): The pull requests it lists.
        degradation (Optional[Degradation]): What it gives in place of the list, when set.
        reachable (bool): Whether the host can be reached.
        calls (List[str]): The operations called.
    """

    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset({GitHostCapability.PULL_REQUESTS})

    def __init__(self) -> None:
        """Create a reachable host with no pull request."""
        super().__init__("stand-in")
        self.pull_requests: List[PullRequest] = []
        self.degradation: Optional[Degradation] = None
        self.reachable = True
        self.calls: List[str] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        """List the pull requests.

        Args:
            state (PullRequestState): Not read.

        Returns:
            Union[List[PullRequest], Degradation]: The degradation when set, else a copy of the pull requests.

        Raises:
            SEGitHostUnreachableError: When the host is off.
        """
        self.calls.append("list_pull_requests")
        if not self.reachable:
            self.logger.error("The stand-in host is off.")
            raise SEGitHostUnreachableError("stand-in", "list_pull_requests", "The host is off.", "Switch the host on.")
        if self.degradation is not None:
            return self.degradation
        return list(self.pull_requests)
