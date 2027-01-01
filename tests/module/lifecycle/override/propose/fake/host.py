from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import List, Optional, Tuple, Union

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from tests.contract.git.host.fake.host import FakeGitHost


class StandInHost(FakeGitHost):
    """A real adapter that pushes a checkout to its local ``origin``, records its pull requests and fails on demand."""

    def __init__(self, folder: Path, fail_on: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        super().__init__(GitConfig.model_validate({"host": "plain"}), GitCaller.PERSON, logger)
        self.folder = folder
        self.fail_on = fail_on
        self.opened: List[Tuple[str, str, str, str]] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, operation: str) -> None:
        if self.fail_on == operation:
            raise SEGitHostRefusedError(self.ID, operation, "The stand-in refuses it.", "Nothing.")

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        self._refuse("push_branch")
        return await self._push_with_git(self.folder, branch)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        self._refuse("open_pull_request")
        self.opened.append((branch, base, title, body))
        return await super().open_pull_request(branch, base, title, body, draft)
