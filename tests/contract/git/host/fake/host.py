from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger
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
from hscaffold.model.extension.adapter.git.enums import CheckState, GitCaller, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError, SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class FakeGitHost(GitHostAdapter):
    """A complete Git host adapter, in memory and with no network: the contract suite's reference.

    Attributes:
        ID (str): ``fake``.
        CAPABILITIES (FrozenSet[GitHostCapability]): Every capability.
        branches (Dict[str, GitBranch]): The branches by name.
        pulls (Dict[int, PullRequest]): The pull requests by number.
        labels (Dict[str, str]): The colour of each label.
        protections (Dict[str, BranchProtection]): The rules set by branch.
        automerge (List[int]): The numbers of the pull requests set to merge by themselves.
        runs (Dict[str, WorkflowRun]): The workflow runs by id.
        releases (List[str]): The tags released.
        issue_count (int): The number of issues created.
        comments (Dict[int, List[ReviewComment]]): The review comments by pull request number.
    """

    ID: ClassVar[str] = "fake"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset(GitHostCapability)

    def __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None:
        super().__init__(config, caller, logger)
        self.branches: Dict[str, GitBranch] = {}
        self.pulls: Dict[int, PullRequest] = {}
        self.labels: Dict[str, str] = {}
        self.protections: Dict[str, BranchProtection] = {}
        self.automerge: List[int] = []
        self.runs: Dict[str, WorkflowRun] = {}
        self.releases: List[str] = []
        self.issue_count = 0
        self.comments: Dict[int, List[ReviewComment]] = {}

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        return [PipelineFile(path=".fake/issue-form.yaml", template="fake-issue-form.yaml.tpl")]

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        return [PipelineFile(path=".fake/ci.yaml", template="fake-ci.yaml.tpl")]

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        self.branches[branch] = GitBranch(name=branch, commit="c0ffee")
        return self.branches[branch]

    async def _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]:
        stored = self.branches.get(branch)
        if stored is None or stored.commit != lease:
            raise SEGitHostRefusedError(
                self.ID,
                "push_branch",
                f"The branch {branch} moved on the remote since it was read: nothing is overwritten.",
                "Read the branch again.",
            )
        return await self._push_branch(branch)

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        self.branches.pop(name, None)
        return None

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        known = self.pulls.get(number)
        if known is None:
            known = PullRequest(
                number=number, address=f"https://fake.example/pull/{number}", head="unknown", base="main"
            )
        self.pulls[number] = known.model_copy(update={"state": PullRequestState.MERGED})
        return self.pulls[number]

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        self.protections[branch] = rules
        return None

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        run = WorkflowRun(id=str(len(self.runs) + 1), workflow=name)
        self.runs[run.id] = run
        return run

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        self.releases.append(tag)
        return None

    async def check_access(self) -> Union[GitAccess, Degradation]:
        return GitAccess(account=GitAccount(login="fake-person"), scopes=["repo"], needed_scopes=["repo"])

    async def current_account(self) -> Union[GitAccount, Degradation]:
        return GitAccount(login="fake-person")

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        return GitAccount(login=handle) if handle == "fake-person" else None

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        return list(self.branches.values())

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        for pull in self.pulls.values():
            if pull.head == branch and pull.state == PullRequestState.OPEN:
                return pull
        return None

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        existing = await self.find_pull_request(branch)
        if existing is not None:
            return existing
        if branch == base:
            raise SEGitHostRefusedError(
                self.ID, "open_pull_request", f"The branch {branch!r} is its own base.", "Use another base."
            )
        number = len(self.pulls) + 1
        pull = PullRequest(
            number=number, address=f"https://fake.example/pull/{number}", head=branch, base=base, draft=draft
        )
        self.pulls[number] = pull
        return pull

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        if number not in self.pulls:
            raise SEGitHostNotFoundError(
                self.ID, "get_pull_request", f"No pull request numbered {number}.", "Use a number that exists."
            )
        return self.pulls[number]

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        return [pull for pull in self.pulls.values() if pull.state == state]

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        self.labels[name] = colour
        return None

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        pull = await self.get_pull_request(number)
        if isinstance(pull, Degradation):
            return pull
        self.pulls[number] = pull.model_copy(update={"labels": [*pull.labels, label]})
        return None

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        self.automerge.append(number)
        return None

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        return [CheckRun(name="fake-check", state=CheckState.SUCCESS)]

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        return self.protections.get(branch, BranchProtection(branch=branch))

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        moment = datetime(2026, 1, 1, tzinfo=UTC)
        return [Approval(account=GitAccount(login="fake-person"), approved_at=moment)]

    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]:
        return self._comments_since(self.comments.get(number, []), since)

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        known = self.comments.get(number, [])
        if all(other.thread != comment.thread for other in known):
            raise SEGitHostRefusedError(
                self.ID,
                "reply_to_comment",
                f"No thread {comment.thread!r} on pull request {number}.",
                "Answer a comment of this pull request.",
            )
        answer = ReviewComment(
            id=f"reply-{len(known) + 1}",
            author="fake-person",
            body=body,
            thread=comment.thread,
            posted_at=datetime.now(UTC),
        )
        self.comments[number] = [*known, answer]
        return answer

    async def milestones(self) -> Union[List[str], Degradation]:
        return ["v1"]

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        return None

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        self.issue_count += 1
        return GitIssue(number=self.issue_count, address=f"https://fake.example/issues/{self.issue_count}")

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        if run.id not in self.runs:
            raise SEGitHostNotFoundError(
                self.ID, "follow_run", f"No workflow run {run.id!r}.", "Follow a run that was started."
            )
        return run.model_copy(update={"state": CheckState.SUCCESS})
