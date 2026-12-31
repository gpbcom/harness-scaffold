from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Union

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError


class StandInHost(PlainGitAdapter):
    """A Git host whose branch listing is the outcome it was built with, and which counts the times it is asked."""

    def __init__(
        self,
        config: GitConfig,
        outcome: Union[List[GitBranch], Degradation, SEGitHostError],
        root: Path,
    ) -> None:
        super().__init__(config, root=root)
        self.outcome = outcome
        self.asked = 0

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        self.asked += 1
        if isinstance(self.outcome, SEGitHostError):
            raise self.outcome
        return self.outcome
