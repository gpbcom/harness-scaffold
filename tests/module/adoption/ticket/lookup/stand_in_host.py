"""A Git host that lists its pull requests, or fails to, and records any call that would change it."""

from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, FrozenSet, List, NoReturn, Optional, Union

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class HostRecorder(GitHostAdapter):
    """A real adapter that gives ``answer`` to a listing, or raises it, and records every write.

    The caller is a person, so that a write a person may make reaches its recording method.
    """

    ID: ClassVar[str] = "github"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset()

    def __init__(self, answer: Union[List[PullRequest], Degradation, Exception]) -> None:
        super().__init__(GitConfig(host=GitHost.GITHUB, repository="acme/api"), GitCaller.PERSON)
        self.answer = answer
        self.listings: List[PullRequestState] = []
        self.writes: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _write(self, operation: str) -> NoReturn:
        self.writes.append(operation)
        raise NotImplementedError(f"The stand-in host is read-only: {operation}.")

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        self._write("push_branch")

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        self._write("delete_branch")

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        self._write("merge_pull_request")

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        self._write("set_branch_protection")

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        self._write("start_workflow")

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        self._write("create_release")

    ############################
    # Publicly Exposed Methods #
    ############################

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        raise NotImplementedError

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        raise NotImplementedError

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        self._write("reply_to_comment")

    async def check_access(self) -> Union[GitAccess, Degradation]:
        raise NotImplementedError

    async def current_account(self) -> Union[GitAccount, Degradation]:
        raise NotImplementedError

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        raise NotImplementedError

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        raise NotImplementedError

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        raise NotImplementedError

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        self._write("open_pull_request")

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        raise NotImplementedError

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        self.listings.append(state)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        self._write("ensure_label")

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        self._write("label_pull_request")

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        self._write("enable_automerge")

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        raise NotImplementedError

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        raise NotImplementedError

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        raise NotImplementedError

    async def milestones(self) -> Union[List[str], Degradation]:
        raise NotImplementedError

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        self._write("close_milestone")

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        self._write("create_issue")

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        raise NotImplementedError
