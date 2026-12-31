from __future__ import annotations

# Standard library imports
from datetime import datetime
from typing import ClassVar, Dict, FrozenSet, List, Optional, Union

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitHostCapability
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from tests.contract.git.host.fake.host import FakeGitHost


class LimitedGitHost(FakeGitHost):
    """A Git host that lacks six capabilities and degrades each of their operations.

    Attributes:
        ID (str): ``limited``.
        CAPABILITIES (FrozenSet[GitHostCapability]): Every capability but ``AUTOMERGE``, ``ACCOUNTS``, ``WORKFLOWS``,
            ``ISSUE_FORMS``, ``BRANCH_PROTECTION`` and ``REVIEW_COMMENTS``.

    Notes:
        - The lease push and the two review comment operations are the defaults of ``GitHostAdapter``, not those of
          the fake it subclasses.
    """

    ID: ClassVar[str] = "limited"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset(GitHostCapability) - {
        GitHostCapability.AUTOMERGE,
        GitHostCapability.ACCOUNTS,
        GitHostCapability.WORKFLOWS,
        GitHostCapability.ISSUE_FORMS,
        GitHostCapability.BRANCH_PROTECTION,
        GitHostCapability.REVIEW_COMMENTS,
    }

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        return self.degrade("issue_form_files", "This host has no issue forms.", "Write the issue text by hand.")

    async def _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]:
        return await GitHostAdapter._push_branch_with_lease(self, branch, lease)

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        return self.degrade("set_branch_protection", "This host has no branch protection.", "Protect it by hand.")

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        return self.degrade("start_workflow", "This host has no workflows.", "Start the pipeline by hand.")

    async def current_account(self) -> Union[GitAccount, Degradation]:
        return self.degrade("current_account", "This host has no accounts.", "Name the account in the config.")

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        return self.degrade("find_account", "This host has no accounts.", "Name the account in the config.")

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        return self.degrade("approvals", "This host has no accounts.", "Read the approvals on the host.")

    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]:
        return await GitHostAdapter.review_comments(self, number, since)

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        return await GitHostAdapter.reply_to_comment(self, number, comment, body)

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        return self.degrade("enable_automerge", "This host has no automerge.", "Merge the pull request by hand.")

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        return self.degrade("read_branch_protection", "This host has no branch protection.", "Read it on the host.")

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        return self.degrade("create_issue", "This host has no issue forms.", "Open the issue by hand.")

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        return self.degrade("follow_run", "This host has no workflows.", "Follow the pipeline by hand.")
