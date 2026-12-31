from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Union

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class StandInHost(PlainGitAdapter):
    """A Git host that gives the comments it holds and records every call made to it."""

    def __init__(self, root: Path, comments: Optional[List[ReviewComment]] = None, degraded: bool = False) -> None:
        super().__init__(GitConfig.model_validate({"host": "plain"}), GitCaller.AGENT, root=root)
        self.comments: List[ReviewComment] = comments if comments is not None else []
        self.degraded = degraded
        self.reads: List[int] = []
        self.writes: List[str] = []

    def _written(self, operation: str) -> Degradation:
        self.writes.append(operation)
        return Degradation(operation=operation, reason="The stand-in writes nothing.", instead="Do it by hand.")

    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]:
        self.reads.append(number)
        if self.degraded:
            return Degradation(operation="review_comments", reason="The host is away.", instead="Read them there.")
        earliest = since if since is not None else datetime.min.replace(tzinfo=UTC)
        return [comment for comment in self.comments if comment.posted_at >= earliest]

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        return self._written("reply_to_comment")

    async def push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]:
        return self._written("push_branch")

    async def delete_branch(self, name: str) -> Optional[Degradation]:
        return self._written("delete_branch")

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        return self._written("open_pull_request")

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        return self._written("ensure_label")

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        return self._written("label_pull_request")

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        return self._written("enable_automerge")

    async def merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        return self._written("merge_pull_request")

    async def set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        return self._written("set_branch_protection")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        return self._written("close_milestone")

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        return self._written("create_issue")

    async def start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        return self._written("start_workflow")

    async def create_release(
        self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None
    ) -> Optional[Degradation]:
        return self._written("create_release")
