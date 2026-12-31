from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Sequence, Tuple, Type, Union

# First-party imports
from hscaffold.core.credential.exception import SECredentialMissingError
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.description.description import GitHostDescription
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError, SEGitHostUnauthorizedError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class StandInHost(GitHostAdapter):
    """A host with no network that takes the identity of a real one, records its calls and pushes with real Git."""

    ID: ClassVar[str] = "stand-in"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset()
    ADDRESS: ClassVar[str] = "https://stand-in.example/pull/{number}"
    SECRET: ClassVar[str] = "stand-in-secret-token-4f9c"
    PUSH_MESSAGE: ClassVar[str] = "! [rejected] non-fast-forward"
    LABEL_REFUSAL: ClassVar[str] = "The token cannot write labels."
    LABEL_DEGRADATION: ClassVar[str] = "The stand-in cannot label a pull request."

    def __init__(
        self,
        root: Path,
        host: Type[GitHostAdapter] = GitHubAdapter,
        push_refused: bool = False,
        credential_missing: bool = False,
        unauthorized: bool = False,
        open_refusal: Optional[str] = None,
        label_refused: bool = False,
        label_degrades: bool = False,
    ) -> None:
        super().__init__(GitConfig(host=GitHost.PLAIN), GitCaller.AGENT)
        vars(self)["ID"] = host.ID
        vars(self)["CAPABILITIES"] = host.CAPABILITIES
        self.root = root
        self.push_refused = push_refused
        self.credential_missing = credential_missing
        self.unauthorized = unauthorized
        self.open_refusal = open_refusal
        self.label_refused = label_refused
        self.label_degrades = label_degrades
        self.calls: List[str] = []
        self.pulls: Dict[str, PullRequest] = {}
        self.opened: List[Tuple[str, str, str, str, bool]] = []
        self.ensured: List[Tuple[str, str]] = []

    def _off(self, operation: str) -> Degradation:
        return Degradation(operation=operation, reason="The stand-in does not do it.", instead="Do it by hand.")

    def describe(self) -> GitHostDescription:
        self.calls.append("describe")
        return super().describe()

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        self.calls.append("issue_form_files")
        return self._off("issue_form_files")

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        self.calls.append("pipeline_files")
        return self._off("pipeline_files")

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        if self.push_refused:
            cause = f"Git refused to push {branch}: {self.PUSH_MESSAGE}."
            raise SEGitHostRefusedError(self.ID, "push_branch", cause, "Fix what Git reports, then push again.")
        return await self._push_with_git(self.root, branch)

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

    async def push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]:
        self.calls.append("push_branch")
        return await super().push_branch(branch, lease)

    async def delete_branch(self, name: str) -> Optional[Degradation]:
        self.calls.append("delete_branch")
        return await super().delete_branch(name)

    async def merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        self.calls.append("merge_pull_request")
        return await super().merge_pull_request(number)

    async def set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        self.calls.append("set_branch_protection")
        return await super().set_branch_protection(branch, rules)

    async def start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        self.calls.append("start_workflow")
        return await super().start_workflow(name, ref, inputs)

    async def create_release(
        self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None
    ) -> Optional[Degradation]:
        self.calls.append("create_release")
        return await super().create_release(tag, notes, assets)

    async def check_access(self) -> Union[GitAccess, Degradation]:
        self.calls.append("check_access")
        return self._off("check_access")

    async def current_account(self) -> Union[GitAccount, Degradation]:
        self.calls.append("current_account")
        return self._off("current_account")

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        self.calls.append("find_account")
        return None

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        self.calls.append("list_branches")
        return self._off("list_branches")

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        self.calls.append("find_pull_request")
        if self.credential_missing:
            raise SECredentialMissingError(f"No credential is stored beside {self.SECRET}.", "Create one.")
        if self.unauthorized:
            cause = f"The credential {self.SECRET} is refused."
            raise SEGitHostUnauthorizedError(self.ID, "find_pull_request", cause, "Create one.")
        return self.pulls.get(branch)

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        self.calls.append("open_pull_request")
        if self.open_refusal is not None:
            raise SEGitHostRefusedError(self.ID, "open_pull_request", self.open_refusal, "Check the branch.")
        number = len(self.opened) + 1
        self.opened.append((branch, base, title, body, draft))
        pull = PullRequest(
            number=number, address=self.ADDRESS.format(number=number), head=branch, base=base, draft=draft
        )
        self.pulls[branch] = pull
        return pull

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        self.calls.append("get_pull_request")
        return self._off("get_pull_request")

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        self.calls.append("list_pull_requests")
        return self._off("list_pull_requests")

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        self.calls.append("ensure_label")
        self.ensured.append((name, colour))
        return None

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        self.calls.append("label_pull_request")
        if self.label_refused:
            raise SEGitHostRefusedError(self.ID, "label_pull_request", self.LABEL_REFUSAL, "Widen the token.")
        if self.label_degrades:
            return Degradation(
                operation="label_pull_request", reason=self.LABEL_DEGRADATION, instead="Label it by hand."
            )
        for head, pull in list(self.pulls.items()):
            if pull.number == number:
                self.pulls[head] = pull.model_copy(update={"labels": [*pull.labels, label]})
        return None

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        self.calls.append("enable_automerge")
        return None

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        self.calls.append("check_status")
        return self._off("check_status")

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        self.calls.append("read_branch_protection")
        return self._off("read_branch_protection")

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        self.calls.append("approvals")
        return self._off("approvals")

    async def milestones(self) -> Union[List[str], Degradation]:
        self.calls.append("milestones")
        return self._off("milestones")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        self.calls.append("close_milestone")
        return None

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        self.calls.append("create_issue")
        return self._off("create_issue")

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        self.calls.append("follow_run")
        return self._off("follow_run")
