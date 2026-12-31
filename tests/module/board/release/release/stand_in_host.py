from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Set, Tuple, Union

from hscaffold.core.credential.exception import SECredentialMissingError
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import CheckState, GitCaller, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
)
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class StandInHost(GitHostAdapter):
    """A host with workflows that records its calls and answers as it was told, with no network.

    ``missing`` names the secrets the host does not hold, and ``secrets_unknown`` makes it unable to say.
    """

    ID: ClassVar[str] = "stand-in"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset(
        {GitHostCapability.PIPELINE, GitHostCapability.WORKFLOWS}
    )
    PIPELINE_PATH: ClassVar[str] = ".github/workflows/ci.yml"
    RUN_ADDRESS: ClassVar[str] = "https://stand-in.example/runs/42"
    CI_FLAG: ClassVar[str] = "STAND_IN_CI"

    def __init__(
        self,
        workflows: bool = True,
        unauthorized: bool = False,
        credential_missing: bool = False,
        refusal: Optional[str] = None,
        degrade: bool = False,
        final: CheckState = CheckState.SUCCESS,
        pending_polls: int = 1,
    ) -> None:
        super().__init__(GitConfig(host=GitHost.PLAIN), GitCaller.PERSON)
        if not workflows:
            vars(self)["CAPABILITIES"] = frozenset({GitHostCapability.PIPELINE})
        self.unauthorized = unauthorized
        self.credential_missing = credential_missing
        self.refusal = refusal
        self.degrade_start = degrade
        self.final = final
        self.pending_polls = pending_polls
        self.started: List[Tuple[str, str, Dict[str, str]]] = []
        self.followed: List[str] = []
        self.merged: List[int] = []
        self.tagged: List[str] = []
        self.missing: Set[str] = set()
        self.secrets_unknown = False
        self.asked: List[str] = []
        self.attached: Dict[str, List[Path]] = {}

    def _off(self, operation: str) -> Degradation:
        return Degradation(operation=operation, reason="The stand-in does not do it.", instead="Do it by hand.")

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        return self._off("issue_form_files")

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        return [PipelineFile(path=self.PIPELINE_PATH, template="ci.yml")]

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        return self._off("push_branch")

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        return self._off("delete_branch")

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        self.merged.append(number)
        return self._off("merge_pull_request")

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        return self._off("set_branch_protection")

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        if self.refusal == "refused":
            raise SEGitHostRefusedError(self.ID, "start_workflow", "The host refuses the workflow.", "Check it.")
        if self.refusal == "not-found":
            raise SEGitHostNotFoundError(self.ID, "start_workflow", "The host has no such workflow.", "Add it.")
        if self.degrade_start:
            return Degradation(
                operation="start_workflow",
                reason="The stand-in cannot start a workflow.",
                instead="Start the workflow by hand on the host.",
            )
        self.started.append((name, ref, dict(inputs)))
        return WorkflowRun(id="42", workflow=name, address=self.RUN_ADDRESS)

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        self.tagged.append(tag)
        return None

    async def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]:
        self.attached.setdefault(tag, []).extend(assets)
        return None

    async def release_assets(self, tag: str) -> Union[List[str], Degradation]:
        return sorted(path.name for path in self.attached.get(tag, []))

    async def secret_exists(self, name: str) -> Union[bool, Degradation]:
        self.asked.append(name)
        if self.secrets_unknown:
            return self._off("secret_exists")
        return name not in self.missing

    async def check_access(self) -> Union[GitAccess, Degradation]:
        if self.credential_missing:
            raise SECredentialMissingError("No credential is stored.", "Create one.")
        if self.unauthorized:
            raise SEGitHostUnauthorizedError(self.ID, "check_access", "The credential is refused.", "Create one.")
        return GitAccess(account=GitAccount(login="ana"))

    async def current_account(self) -> Union[GitAccount, Degradation]:
        return GitAccount(login="ana")

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        return None

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        return self._off("list_branches")

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        return None

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        return self._off("open_pull_request")

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        return self._off("get_pull_request")

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        return self._off("list_pull_requests")

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        return None

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        return None

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        return None

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        return self._off("check_status")

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        return self._off("read_branch_protection")

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        return self._off("approvals")

    async def milestones(self) -> Union[List[str], Degradation]:
        return self._off("milestones")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        return None

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        return self._off("create_issue")

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        self.followed.append(run.id)
        state = CheckState.PENDING if len(self.followed) <= self.pending_polls else self.final
        return WorkflowRun(id=run.id, workflow=run.workflow, state=state, address=self.RUN_ADDRESS)
