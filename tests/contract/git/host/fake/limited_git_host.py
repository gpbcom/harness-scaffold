from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, FrozenSet, List, Optional, Union

# First-party imports
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitHostCapability
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from tests.contract.git.host.fake.host import FakeGitHost


class LimitedGitHost(FakeGitHost):
    """A Git host that lacks five capabilities and degrades each of their operations.

    Attributes:
        ID (str): ``limited``.
        CAPABILITIES (FrozenSet[GitHostCapability]): Every capability but ``AUTOMERGE``, ``ACCOUNTS``, ``WORKFLOWS``,
            ``ISSUE_FORMS`` and ``BRANCH_PROTECTION``.
    """

    ID: ClassVar[str] = "limited"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset(GitHostCapability) - {
        GitHostCapability.AUTOMERGE,
        GitHostCapability.ACCOUNTS,
        GitHostCapability.WORKFLOWS,
        GitHostCapability.ISSUE_FORMS,
        GitHostCapability.BRANCH_PROTECTION,
    }

    def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        return self.degrade("set_branch_protection", "This host has no branch protection.", "Protect it by hand.")

    def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        return self.degrade("start_workflow", "This host has no workflows.", "Start the pipeline by hand.")

    def current_account(self) -> Union[GitAccount, Degradation]:
        return self.degrade("current_account", "This host has no accounts.", "Name the account in the config.")

    def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        return self.degrade("find_account", "This host has no accounts.", "Name the account in the config.")

    def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        return self.degrade("approvals", "This host has no accounts.", "Read the approvals on the host.")

    def enable_automerge(self, number: int) -> Optional[Degradation]:
        return self.degrade("enable_automerge", "This host has no automerge.", "Merge the pull request by hand.")

    def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        return self.degrade("read_branch_protection", "This host has no branch protection.", "Read it on the host.")

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        return self.degrade("issue_form_files", "This host has no issue forms.", "Write the issue text by hand.")

    def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        return self.degrade("create_issue", "This host has no issue forms.", "Open the issue by hand.")

    def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        return self.degrade("follow_run", "This host has no workflows.", "Follow the pipeline by hand.")
