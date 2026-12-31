from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Tuple, Union

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnreachableError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue


class HostStandIn(PlainGitAdapter):
    ISSUE_ADDRESS = "https://stand-in.example/issues/7"

    def __init__(
        self,
        root: Path,
        caller: GitCaller = GitCaller.AGENT,
        label_degradation: bool = False,
        issue_degradation: bool = False,
        issue_error: Optional[SEGitHostError] = None,
    ) -> None:
        super().__init__(GitConfig.model_validate({"host": "plain"}), caller, root=root)
        self.label_degradation = label_degradation
        self.issue_degradation = issue_degradation
        self.issue_error = issue_error
        self.labels: List[Tuple[str, str]] = []
        self.issues: List[Tuple[str, str, List[str]]] = []

    @staticmethod
    def unreachable() -> SEGitHostUnreachableError:
        return SEGitHostUnreachableError("plain", "create_issue", "The host does not answer.", "Try again later.")

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        self.labels.append((name, colour))
        if self.label_degradation:
            return Degradation(operation="ensure_label", reason="The host has no labels.", instead="Add it by hand.")
        return None

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        self.issues.append((title, body, labels))
        if self.issue_error is not None:
            raise self.issue_error
        if self.issue_degradation:
            return Degradation(operation="create_issue", reason="The host has no issues.", instead="File it by hand.")
        return GitIssue(number=7, address=self.ISSUE_ADDRESS)
