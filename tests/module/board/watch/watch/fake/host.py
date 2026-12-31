from __future__ import annotations

# Standard library imports
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from tests.contract.git.host.fake.host import FakeGitHost


class WatchHost(FakeGitHost):
    """A fake host that serves set pull requests and comments and records every call of the operations it has."""

    def __init__(self) -> None:
        super().__init__(GitConfig(host=GitHost.GITHUB))
        self.calls: List[Tuple[str, str]] = []
        self.error: Optional[SEGitHostError] = None
        self.degraded = False

    def _record(self, operation: str, *arguments: Union[str, int, bool, datetime, None]) -> None:
        self.calls.append((operation, repr(arguments)))

    def _refusal(self, operation: str) -> Optional[Degradation]:
        if self.error is not None:
            raise self.error
        if self.degraded:
            return Degradation(operation=operation, reason="The host does not answer.", instead="Try again later.")
        return None

    def operations(self) -> List[str]:
        return [operation for operation, _ in self.calls]

    async def current_account(self) -> Union[GitAccount, Degradation]:
        self._record("current_account")
        return self._refusal("current_account") or await super().current_account()

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        self._record("list_pull_requests", state.value)
        return self._refusal("list_pull_requests") or await super().list_pull_requests(state)

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        self._record("get_pull_request", number)
        return self._refusal("get_pull_request") or await super().get_pull_request(number)

    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]:
        self._record("review_comments", number, since)
        return self._refusal("review_comments") or await super().review_comments(number, since)

    async def merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        self._record("merge_pull_request", number)
        return await super().merge_pull_request(number)

    async def push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]:
        self._record("push_branch", branch)
        return await super().push_branch(branch, lease)

    async def delete_branch(self, name: str) -> Optional[Degradation]:
        self._record("delete_branch", name)
        return await super().delete_branch(name)

    async def set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        self._record("set_branch_protection", branch)
        return await super().set_branch_protection(branch, rules)

    async def start_workflow(
        self, name: str, ref: str, inputs: Optional[Dict[str, str]] = None
    ) -> Union[WorkflowRun, Degradation]:
        self._record("start_workflow", name, ref)
        return await super().start_workflow(name, ref, inputs or {})

    async def create_release(
        self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None
    ) -> Optional[Degradation]:
        self._record("create_release", tag)
        return await super().create_release(tag, notes, assets)

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        self._record("label_pull_request", number, label)
        return await super().label_pull_request(number, label)

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        self._record("ensure_label", name)
        return await super().ensure_label(name, colour)

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        self._record("enable_automerge", number)
        return await super().enable_automerge(number)

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        self._record("open_pull_request", branch, base)
        return await super().open_pull_request(branch, base, title, body, draft)

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        self._record("reply_to_comment", number, comment.id)
        return await super().reply_to_comment(number, comment, body)

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        self._record("create_issue")
        return await super().create_issue(title, body, labels)

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        self._record("close_milestone", name)
        return await super().close_milestone(name)
