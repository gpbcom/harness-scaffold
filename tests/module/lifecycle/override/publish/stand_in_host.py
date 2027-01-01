from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Tuple, Union

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest


class StandInHost(PlainGitAdapter):
    """Push with real Git to the checkout's remote, record every call and fail on demand."""

    def __init__(
        self,
        root: Path,
        push_failure: Optional[Union[SEGitHostRefusedError, Degradation]] = None,
        request_failure: Optional[Union[SEGitHostRefusedError, Degradation]] = None,
    ) -> None:
        super().__init__(GitConfig(host=GitHost.PLAIN), GitCaller.PERSON, root=root)
        self.push_failure = push_failure
        self.request_failure = request_failure
        self.pushed: List[str] = []
        self.requests: List[Tuple[str, str, str, str]] = []

    ############################
    # Internal Helpers Methods #
    ############################

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        self.pushed.append(branch)
        if isinstance(self.push_failure, SEGitHostRefusedError):
            raise self.push_failure
        if self.push_failure is not None:
            return self.push_failure
        return await super()._push_branch(branch)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        self.requests.append((branch, base, title, body))
        if isinstance(self.request_failure, SEGitHostRefusedError):
            raise self.request_failure
        if self.request_failure is not None:
            return self.request_failure
        return PullRequest(number=1, address="https://example.invalid/pull/1", head=branch, base=base)
