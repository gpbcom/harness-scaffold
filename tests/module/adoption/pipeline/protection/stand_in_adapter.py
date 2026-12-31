from __future__ import annotations

from typing import Dict, Union

from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection


class StandInAdapter(GitLabAdapter):
    def __init__(self, answers: Dict[str, Union[BranchProtection, Degradation, SEGitHostError]]) -> None:
        super().__init__(GitConfig.model_validate({"host": "gitlab", "repository": "acme/api"}), GitCaller.AGENT)
        self.answers = answers

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        answer = self.answers[branch]
        if isinstance(answer, SEGitHostError):
            raise answer
        return answer
