from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Union

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.exception import SEGitHostUnreachableError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from tests.module.board.publication.publication.stand_in_host import StandInHost


class PullRequestHost(StandInHost):
    """The host with no network whose pull requests are given by branch, and that can be unreachable."""

    def __init__(self, root: Path) -> None:
        super().__init__(root)
        self.unreachable: bool = False
        self.failed_checks: int = 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def add_pull_request(self, branch: str, number: int) -> None:
        address = self.ADDRESS.format(number=number)
        self.pulls[branch] = PullRequest(number=number, address=address, head=branch, base="develop")

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        if self.unreachable:
            self.calls.append("find_pull_request")
            cause = "The host cannot be reached."
            raise SEGitHostUnreachableError(self.ID, "find_pull_request", cause, "Try again later.")
        return await super().find_pull_request(branch)

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        self.calls.append("check_status")
        return [CheckRun(name=f"check-{number}", state=CheckState.FAILURE) for number in range(self.failed_checks)]
