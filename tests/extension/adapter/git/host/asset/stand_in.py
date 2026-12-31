from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from tests.contract.git.host.fake.host import FakeGitHost


class RecordingGitHost(FakeGitHost):
    """A Git host that records the releases it creates and leaves the files and the secrets to the base adapter.

    Attributes:
        created (List[Tuple[str, str]]): The tag and the notes of each ``_create_release`` call.
        answer (Optional[Degradation]): What ``_create_release`` returns.
    """

    def __init__(
        self,
        config: GitConfig,
        caller: GitCaller = GitCaller.PERSON,
        answer: Optional[Degradation] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(config, caller, logger)
        self.created: List[Tuple[str, str]] = []
        self.answer = answer

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        self.created.append((tag, notes))
        return self.answer
