from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest


class StandInHost(PlainGitAdapter):
    """A host with pull requests, labels and automerge that records its calls, and pushes for real through Git.

    A test sets ``find_answer``, ``open_answer``, ``label_answer`` or ``automerge_answer`` to make that call raise the
    given error or return the given degradation.
    """

    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset(
        {GitHostCapability.PULL_REQUESTS, GitHostCapability.LABELS, GitHostCapability.AUTOMERGE}
    )
    PUSH_ACTION: ClassVar[str] = "Fix what the stand-in host reports, then push again."

    def __init__(
        self, config: GitConfig, root: Path, push_failures: int = 0, caller: GitCaller = GitCaller.AGENT
    ) -> None:
        super().__init__(config, caller, root=root)
        self.push_failures = push_failures
        self.pushes: List[str] = []
        self.opened: List[Tuple[str, str, str, str]] = []
        self.labelled: List[Tuple[int, str]] = []
        self.automerged: List[int] = []
        self.merge_attempts: List[int] = []
        self.requests: Dict[str, PullRequest] = {}
        self.find_answer: Optional[Union[SEGitHostError, Degradation]] = None
        self.open_answer: Optional[Union[SEGitHostError, Degradation]] = None
        self.label_answer: Optional[Union[SEGitHostError, Degradation]] = None
        self.automerge_answer: Optional[Union[SEGitHostError, Degradation]] = None

    def _answer(self, answer: Optional[Union[SEGitHostError, Degradation]]) -> Optional[Degradation]:
        if isinstance(answer, SEGitHostError):
            raise answer
        return answer

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        self.pushes.append(branch)
        if self.push_failures > 0:
            self.push_failures -= 1
            raise SEGitHostRefusedError(
                self.ID, "push_branch", f"The stand-in host refuses to push {branch}.", self.PUSH_ACTION
            )
        return await super()._push_branch(branch)

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        return self._answer(self.find_answer) or self.requests.get(branch)

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        self.opened.append((branch, base, title, body))
        degradation = self._answer(self.open_answer)
        if degradation is not None:
            return degradation
        number = len(self.requests) + 1
        return self.requests.setdefault(
            branch,
            PullRequest(number=number, address=f"https://host.example/pull/{number}", head=branch, base=base),
        )

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        self.labelled.append((number, label))
        return self._answer(self.label_answer)

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        self.automerged.append(number)
        return self._answer(self.automerge_answer)

    async def merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        self.merge_attempts.append(number)
        return await super().merge_pull_request(number)
