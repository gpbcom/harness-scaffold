from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, FrozenSet, List, Optional, Union

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitAccountKind, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class StandInHost(GitHostAdapter):
    """A Git host whose credential belongs to one given account.

    Attributes:
        ID (ClassVar[str]): ``stand-in``.
        DISPLAY_NAME (ClassVar[str]): ``Stand-in``.
        CAPABILITIES (FrozenSet[GitHostCapability]): ``ACCOUNTS``, or nothing as on plain Git.
        login (str): The login of the account.
        kind (GitAccountKind): Whether the account is a person or an automation.
    """

    ID: ClassVar[str] = "stand-in"
    DISPLAY_NAME: ClassVar[str] = "Stand-in"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset({GitHostCapability.ACCOUNTS})

    def __init__(self, login: str, kind: GitAccountKind = GitAccountKind.PERSON, accounts: bool = True) -> None:
        """Create the host.

        Args:
            login (str): The login of the account.
            kind (GitAccountKind): The kind of the account.
            accounts (bool): Whether the host has the ``ACCOUNTS`` capability.
        """
        super().__init__(GitConfig.model_validate({"host": "plain"}))
        self.login = login
        self.kind = kind
        if not accounts:
            self.CAPABILITIES = frozenset()  # type: ignore[misc]

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsupported(self, operation: str) -> Degradation:
        """Report an operation the stand-in does not do.

        Args:
            operation (str): The operation.

        Returns:
            Degradation: The degradation.
        """
        return self.degrade(operation, "The stand-in does not do it.", "Nothing.")

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        """Push nothing.

        Args:
            branch (str): Not read.

        Returns:
            Union[GitBranch, Degradation]: A degradation.
        """
        return self._unsupported("push_branch")

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        """Delete nothing.

        Args:
            name (str): Not read.

        Returns:
            Optional[Degradation]: A degradation.
        """
        return self._unsupported("delete_branch")

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Merge nothing.

        Args:
            number (int): Not read.

        Returns:
            Union[PullRequest, Degradation]: A degradation.
        """
        return self._unsupported("merge_pull_request")

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        """Protect nothing.

        Args:
            branch (str): Not read.
            rules (BranchProtection): Not read.

        Returns:
            Optional[Degradation]: A degradation.
        """
        return self._unsupported("set_branch_protection")

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        """Start nothing.

        Args:
            name (str): Not read.
            ref (str): Not read.
            inputs (Dict[str, str]): Not read.

        Returns:
            Union[WorkflowRun, Degradation]: A degradation.
        """
        return self._unsupported("start_workflow")

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        """Release nothing.

        Args:
            tag (str): Not read.
            notes (str): Not read.

        Returns:
            Optional[Degradation]: A degradation.
        """
        return self._unsupported("create_release")

    ############################
    # Publicly Exposed Methods #
    ############################

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        """Give nothing.

        Returns:
            Union[List[PipelineFile], Degradation]: A degradation.
        """
        return self._unsupported("issue_form_files")

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        """Give nothing.

        Args:
            config (HarnessConfig): Not read.

        Returns:
            Union[List[PipelineFile], Degradation]: A degradation.
        """
        return self._unsupported("pipeline_files")

    async def check_access(self) -> Union[GitAccess, Degradation]:
        """Check nothing.

        Returns:
            Union[GitAccess, Degradation]: A degradation.
        """
        return self._unsupported("check_access")

    async def current_account(self) -> Union[GitAccount, Degradation]:
        """Give the account of the credential.

        Returns:
            Union[GitAccount, Degradation]: The account, a degradation on a host with no accounts.
        """
        if GitHostCapability.ACCOUNTS not in self.CAPABILITIES:
            return self._unsupported("current_account")
        return GitAccount(login=self.login, kind=self.kind)

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        """Find no account.

        Args:
            handle (str): Not read.

        Returns:
            Optional[Union[GitAccount, Degradation]]: ``None``.
        """
        return None

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        """List nothing.

        Returns:
            Union[List[GitBranch], Degradation]: A degradation.
        """
        return self._unsupported("list_branches")

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        """Find nothing.

        Args:
            branch (str): Not read.

        Returns:
            Optional[Union[PullRequest, Degradation]]: A degradation.
        """
        return self._unsupported("find_pull_request")

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        """Open nothing.

        Args:
            branch (str): Not read.
            base (str): Not read.
            title (str): Not read.
            body (str): Not read.
            draft (bool): Not read.

        Returns:
            Union[PullRequest, Degradation]: A degradation.
        """
        return self._unsupported("open_pull_request")

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Read nothing.

        Args:
            number (int): Not read.

        Returns:
            Union[PullRequest, Degradation]: A degradation.
        """
        return self._unsupported("get_pull_request")

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        """List nothing.

        Args:
            state (PullRequestState): Not read.

        Returns:
            Union[List[PullRequest], Degradation]: A degradation.
        """
        return self._unsupported("list_pull_requests")

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        """Create nothing.

        Args:
            name (str): Not read.
            colour (str): Not read.

        Returns:
            Optional[Degradation]: A degradation.
        """
        return self._unsupported("ensure_label")

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        """Label nothing.

        Args:
            number (int): Not read.
            label (str): Not read.

        Returns:
            Optional[Degradation]: A degradation.
        """
        return self._unsupported("label_pull_request")

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        """Enable nothing.

        Args:
            number (int): Not read.

        Returns:
            Optional[Degradation]: A degradation.
        """
        return self._unsupported("enable_automerge")

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        """Read nothing.

        Args:
            ref (str): Not read.

        Returns:
            Union[List[CheckRun], Degradation]: A degradation.
        """
        return self._unsupported("check_status")

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        """Read nothing.

        Args:
            branch (str): Not read.

        Returns:
            Union[BranchProtection, Degradation]: A degradation.
        """
        return self._unsupported("read_branch_protection")

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        """List nothing.

        Args:
            number (int): Not read.

        Returns:
            Union[List[Approval], Degradation]: A degradation.
        """
        return self._unsupported("approvals")

    async def milestones(self) -> Union[List[str], Degradation]:
        """List nothing.

        Returns:
            Union[List[str], Degradation]: A degradation.
        """
        return self._unsupported("milestones")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Close nothing.

        Args:
            name (str): Not read.

        Returns:
            Optional[Degradation]: A degradation.
        """
        return self._unsupported("close_milestone")

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        """Create nothing.

        Args:
            title (str): Not read.
            body (str): Not read.
            labels (List[str]): Not read.

        Returns:
            Union[GitIssue, Degradation]: A degradation.
        """
        return self._unsupported("create_issue")

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        """Follow nothing.

        Args:
            run (WorkflowRun): Not read.

        Returns:
            Union[WorkflowRun, Degradation]: A degradation.
        """
        return self._unsupported("follow_run")
