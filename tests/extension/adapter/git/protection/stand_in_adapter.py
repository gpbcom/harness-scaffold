from __future__ import annotations

# Standard library imports
from typing import Union

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection


class ScriptedGitLabAdapter(GitLabAdapter):
    def __init__(self, outcome: Union[BranchProtection, Degradation, SEGitHostError]) -> None:
        super().__init__(GitConfig(host=GitHost.GITLAB, repository="acme/api"), GitCaller.AGENT)
        self.outcome = outcome

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        if isinstance(self.outcome, SEGitHostError):
            raise self.outcome
        return self.outcome
