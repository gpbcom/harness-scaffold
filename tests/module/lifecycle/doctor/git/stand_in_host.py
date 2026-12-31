from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Type, Union

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class StandInHost(GitHostAdapter):
    """A Git host adapter whose ``check_access`` gives the answer its constructor was told, and nothing else works.

    Attributes:
        ID (str): ``github``, the host name of the test ``harness.yaml``.
        CAPABILITIES (FrozenSet[GitHostCapability]): None.
        OUTCOME (Optional[Union[GitAccess, Degradation, SEGitHostError]]): The class-level answer.
        outcome (Optional[Union[GitAccess, Degradation, SEGitHostError]]): The answer given.
    """

    ID: ClassVar[str] = "github"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset()
    OUTCOME: ClassVar[Optional[Union[GitAccess, Degradation, SEGitHostError]]] = None

    def __init__(
        self,
        config: GitConfig,
        caller: GitCaller = GitCaller.AGENT,
        outcome: Optional[Union[GitAccess, Degradation, SEGitHostError]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(config, caller, logger)
        self.outcome = outcome if outcome is not None else self.OUTCOME

    @staticmethod
    def scenario(name: str) -> Type[StandInHost]:
        """Make the class a registry builds with the host's two arguments, answering the named scenario."""
        needed = ["repo", "workflow"]
        access = {"account": {"login": "octocat"}, "scopes": needed, "needed_scopes": needed}
        outcomes: Dict[str, Union[GitAccess, Degradation, SEGitHostError]] = {
            "held": GitAccess.model_validate(access),
            "missing": GitAccess.model_validate({**access, "scopes": ["repo"]}),
            "excess": GitAccess.model_validate({**access, "scopes": ["repo", "workflow", "admin:org", "delete_repo"]}),
            "degraded": Degradation(
                operation="check_access",
                reason="The scopes cannot be read.",
                instead="Give the scopes repo and workflow.",
            ),
            "refused": SEGitHostUnauthorizedError(
                "github",
                "check_access",
                "The credential HSCAFFOLD_GITHUB_TOKEN is missing.",
                "Run hscaffold credentials set github.",
            ),
            "unreachable": SEGitHostUnreachableError(
                "github",
                "check_access",
                "The host api.github.com cannot be reached.",
                "Check the network and git.site, then run hscaffold doctor again.",
            ),
        }
        return type("ScenarioStandInHost", (StandInHost,), {"OUTCOME": outcomes[name]})

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        raise NotImplementedError

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        raise NotImplementedError

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        raise NotImplementedError

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        raise NotImplementedError

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        raise NotImplementedError

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        raise NotImplementedError

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        raise NotImplementedError

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        raise NotImplementedError

    async def check_access(self) -> Union[GitAccess, Degradation]:
        if isinstance(self.outcome, SEGitHostError):
            raise self.outcome
        if self.outcome is None:
            raise NotImplementedError
        return self.outcome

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
        raise NotImplementedError

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        raise NotImplementedError

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        raise NotImplementedError

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        raise NotImplementedError

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        raise NotImplementedError

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        raise NotImplementedError

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        raise NotImplementedError

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        raise NotImplementedError

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        raise NotImplementedError

    async def milestones(self) -> Union[List[str], Degradation]:
        raise NotImplementedError

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        raise NotImplementedError

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        raise NotImplementedError

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        raise NotImplementedError
