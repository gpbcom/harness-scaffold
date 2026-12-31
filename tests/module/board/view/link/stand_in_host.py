from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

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
from hscaffold.model.extension.adapter.git.enums import GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class StandInHost(GitHostAdapter):
    """A host that answers pull requests and checks from the data it was given, and records each call."""

    ID: ClassVar[str] = "link-stand-in"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset(
        {GitHostCapability.CHECK_STATUS, GitHostCapability.PULL_REQUESTS}
    )

    def __init__(
        self,
        pulls: Optional[Dict[str, Union[PullRequest, Degradation]]] = None,
        checks: Optional[Dict[str, Union[List[CheckRun], Degradation]]] = None,
        errors: Optional[Dict[str, SEGitHostError]] = None,
    ) -> None:
        super().__init__(GitConfig(host=GitHost.PLAIN))
        self.pulls = dict(pulls or {})
        self.checks = dict(checks or {})
        self.errors = dict(errors or {})
        self.calls: List[Tuple[str, str]] = []

    def _off(self, operation: str) -> Degradation:
        return Degradation(operation=operation, reason="The stand-in does not do it.", instead="Do it by hand.")

    def _answer(self, operation: str, ref: str) -> None:
        self.calls.append((operation, ref))
        if ref in self.errors:
            raise self.errors[ref]

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        return self._off("issue_form_files")

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        return self._off("pipeline_files")

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        self._answer("find_pull_request", branch)
        return self.pulls.get(branch)

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        self._answer("check_status", ref)
        return self.checks.get(ref, [])

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        return self._off("push_branch")

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        return self._off("delete_branch")

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        return self._off("merge_pull_request")

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        return self._off("set_branch_protection")

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        return self._off("start_workflow")

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        return self._off("create_release")

    async def check_access(self) -> Union[GitAccess, Degradation]:
        return self._off("check_access")

    async def current_account(self) -> Union[GitAccount, Degradation]:
        return self._off("current_account")

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        return None

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        return self._off("list_branches")

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        return self._off("open_pull_request")

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        return self._off("get_pull_request")

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        return self._off("list_pull_requests")

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        return self._off("ensure_label")

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        return self._off("label_pull_request")

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        return self._off("enable_automerge")

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        return self._off("read_branch_protection")

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        return self._off("approvals")

    async def milestones(self) -> Union[List[str], Degradation]:
        return self._off("milestones")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        return self._off("close_milestone")

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        return self._off("create_issue")

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        return self._off("follow_run")
