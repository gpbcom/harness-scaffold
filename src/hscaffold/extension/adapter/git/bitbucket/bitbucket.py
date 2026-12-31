from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.extension.adapter.git.bitbucket.reader.reader import BitbucketReader
from hscaffold.extension.adapter.git.bitbucket.release.release import BitbucketDownloads
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostUnauthorizedError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class BitbucketAdapter(GitHostAdapter):
    """Git host adapter for Bitbucket Cloud (I-T03-01, REQ-T03-04).

    Attributes:
        ID (ClassVar[str]): The ``git.host`` value of the adapter.
        DISPLAY_NAME (ClassVar[str]): The name of the host as a person reads it.
        REMOTE_HOSTS (ClassVar[Tuple[str, ...]]): The host names of the remotes the adapter claims.
        CI_PATHS (ClassVar[Tuple[str, ...]]): The glob patterns of the CI files, relative to the project root.
        CI_FLAG (ClassVar[str]): The environment variable the host's CI sets in a run.
        CI_ACTOR (ClassVar[str]): The variable that holds the actor of the run.
        CAPABILITIES (ClassVar[FrozenSet[GitHostCapability]]): Accounts, branch protection, check status, the
            pipeline file, pull requests and review comments.
        PIPELINE_PATH (ClassVar[str]): The path of the pipeline file in the repository.
        PIPELINE_TEMPLATE (ClassVar[str]): The template the pipeline file is rendered from.
        REASONS (ClassVar[Dict[str, str]]): Why Bitbucket cannot do each degraded operation.
        INSTEAD (ClassVar[Dict[str, str]]): What is done instead of each degraded operation.
        api (BitbucketApi): The HTTP client of the Bitbucket Cloud REST API.
        reader (BitbucketReader): The reads and writes of the repository.
        downloads (BitbucketDownloads): The files of the releases and the pipeline variables.
        logger (Logger): Logger of the adapter.

    Notes:
        - **The adapter only composes its helpers, and the token never appears in a log, an answer or an error.**
        - A degradation makes no network call.
    """

    ID: ClassVar[str] = "bitbucket"
    DISPLAY_NAME: ClassVar[str] = "Bitbucket"
    REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ("bitbucket.org",)
    CI_PATHS: ClassVar[Tuple[str, ...]] = ("bitbucket-pipelines.yml",)
    CI_FLAG: ClassVar[str] = "BITBUCKET_BUILD_NUMBER"
    CI_ACTOR: ClassVar[str] = "BITBUCKET_STEP_TRIGGERER_UUID"
    PIPELINE_PATH: ClassVar[str] = "bitbucket-pipelines.yml"
    PIPELINE_TEMPLATE: ClassVar[str] = "pipeline/ci.yml"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset(
        {
            GitHostCapability.ACCOUNTS,
            GitHostCapability.BRANCH_PROTECTION,
            GitHostCapability.CHECK_STATUS,
            GitHostCapability.PIPELINE,
            GitHostCapability.PULL_REQUESTS,
            GitHostCapability.REVIEW_COMMENTS,
        }
    )
    REASONS: ClassVar[Dict[str, str]] = {
        "push_branch": "The Bitbucket API takes no push.",
        "ensure_label": "Bitbucket pull requests have no labels.",
        "label_pull_request": "Bitbucket pull requests have no labels.",
        "enable_automerge": "Bitbucket has no automerge of a pull request through its API.",
        "milestones": "Bitbucket has no milestones.",
        "close_milestone": "Bitbucket has no milestones.",
        "create_issue": "Bitbucket reads no issue form.",
        "issue_form_files": "Bitbucket reads no issue form.",
        "start_workflow": "This adapter starts no pipeline.",
        "follow_run": "This adapter starts no pipeline.",
        "create_release": "Bitbucket has no releases.",
        "read_branch_protection": "The token may not read the branch restrictions.",
        "set_branch_protection": "Bitbucket Cloud has no signed-commit restriction.",
    }
    INSTEAD: ClassVar[Dict[str, str]] = {
        "push_branch": "Run git push --set-upstream origin {branch}.",
        "ensure_label": "The pull request will not merge by itself.",
        "label_pull_request": "The pull request will not merge by itself.",
        "enable_automerge": "The pipeline of the project or a person merges once the checks pass.",
        "milestones": "The project-management tool keeps them.",
        "close_milestone": "The project-management tool keeps them.",
        "create_issue": "The issue goes to the project-management tool.",
        "issue_form_files": "The issue goes to the project-management tool.",
        "start_workflow": "A person starts the pipeline in Bitbucket.",
        "follow_run": "A person follows the pipeline in Bitbucket.",
        "create_release": "A person tags the release in Bitbucket.",
        "read_branch_protection": "A person reads the restrictions in the repository settings.",
        "set_branch_protection": "The other restrictions are set, and commits are not required to be signed.",
    }

    def __init__(
        self,
        config: GitConfig,
        caller: GitCaller = GitCaller.AGENT,
        api: Optional[BitbucketApi] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter.

        Args:
            config (GitConfig): The Git configuration.
            caller (GitCaller): Who calls the adapter.
            api (Optional[BitbucketApi]): The HTTP client, one built from the configuration when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(config, caller)
        self.logger = logger if logger else getLogger(__name__)
        self.api = api if api else BitbucketApi(repository=config.repository, site=config.site)
        self.reader = BitbucketReader(self.api)
        self.downloads = BitbucketDownloads(self.api)

    ############################
    # Internal Helpers Methods #
    ############################

    def _degraded(self, operation: str, branch: str = "") -> Degradation:
        """Build the degradation of one operation, with no network call.

        Args:
            operation (str): The operation that degrades.
            branch (str): The branch the text of the alternative names, when it does.

        Returns:
            Degradation: The degradation, reported through ``degrade``.
        """
        return self.degrade(operation, self.REASONS[operation], self.INSTEAD[operation].format(branch=branch))

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        """Report that the API takes no push.

        Args:
            branch (str): The branch to push.

        Returns:
            Union[GitBranch, Degradation]: The degradation.
        """
        return self._degraded("push_branch", branch)

    async def _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]:
        """Report that the API takes no push, with a lease as without one.

        Args:
            branch (str): The branch to push.
            lease (str): The commit the remote branch must still be at.

        Returns:
            Union[GitBranch, Degradation]: The degradation of the plain push, with no call made.
        """
        return self._degraded("push_branch", branch)

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        """Delete one branch.

        Args:
            name (str): The branch to delete.

        Returns:
            Optional[Degradation]: ``None`` when done.
        """
        await self.reader.remove_branch(name)
        self.logger.info("Deleted the branch %s.", name)
        return None

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Merge one pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[PullRequest, Degradation]: The pull request after the merge.
        """
        return await self.reader.merge_pull_request(number)

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        """Write the restrictions of one branch.

        Args:
            branch (str): The branch.
            rules (BranchProtection): The rules to set.

        Returns:
            Optional[Degradation]: The degradation when signed commits are asked for, else ``None``.
        """
        await self.reader.write_protection(branch, rules)
        self.logger.info("Set the restrictions of the branch %s.", branch)
        if rules.signed_commits:
            return self._degraded("set_branch_protection")
        return None

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        """Report that the adapter starts no pipeline.

        Args:
            name (str): The workflow name.
            ref (str): The reference to run it on.
            inputs (Dict[str, str]): The workflow inputs.

        Returns:
            Union[WorkflowRun, Degradation]: The degradation.
        """
        return self._degraded("start_workflow")

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        """Report that Bitbucket has no releases.

        Args:
            tag (str): The tag of the release.
            notes (str): The release notes.

        Returns:
            Optional[Degradation]: The degradation.
        """
        return self._degraded("create_release")

    async def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]:
        """Upload the files of a release to the Downloads of the repository.

        Args:
            tag (str): The tag of the release.
            assets (List[Path]): The files to attach.

        Returns:
            Optional[Degradation]: ``None`` when every file is there, else the degradation naming the refused ones.
        """
        return await self.downloads.attach(tag, assets)

    ############################
    # Publicly Exposed Methods #
    ############################

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        """Report that Bitbucket reads no issue form.

        Returns:
            Union[List[PipelineFile], Degradation]: The degradation.
        """
        return self._degraded("issue_form_files")

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        """Name the Bitbucket pipeline file the engine renders.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            Union[List[PipelineFile], Degradation]: The one pipeline file.
        """
        return [PipelineFile(path=self.PIPELINE_PATH, template=self.PIPELINE_TEMPLATE)]

    async def release_assets(self, tag: str) -> Union[List[str], Degradation]:
        """List the files of the Downloads, which every release shares.

        Args:
            tag (str): The tag of the release.

        Returns:
            Union[List[str], Degradation]: The file names, sorted.
        """
        return await self.downloads.names()

    async def secret_exists(self, name: str) -> Union[bool, Degradation]:
        """Say whether the repository has a pipeline variable of a name.

        Args:
            name (str): The exact key of the variable.

        Returns:
            Union[bool, Degradation]: Whether it exists.
        """
        return await self.downloads.secret_exists(name)

    async def check_access(self) -> Union[GitAccess, Degradation]:
        """Check the access the token gives.

        Returns:
            Union[GitAccess, Degradation]: The account, the scopes of the token and the scopes needed.
        """
        return await self.reader.access()

    async def current_account(self) -> Union[GitAccount, Degradation]:
        """Give the account the token belongs to.

        Returns:
            Union[GitAccount, Degradation]: The account.
        """
        return await self._verified_account(self.reader.me)

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        """Find an account by its handle.

        Args:
            handle (str): The handle to look for.

        Returns:
            Optional[Union[GitAccount, Degradation]]: The account, or ``None`` when Bitbucket has none.
        """
        return await self.reader.look_up(handle)

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        """List the branches of the repository.

        Returns:
            Union[List[GitBranch], Degradation]: The branches.
        """
        return await self.reader.branches()

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        """Find the open pull request of a branch.

        Args:
            branch (str): The head branch.

        Returns:
            Optional[Union[PullRequest, Degradation]]: The pull request, or ``None`` when none is open.
        """
        return await self.reader.find_open_pull_request(branch)

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        """Open a pull request, or give the open one of the branch.

        Args:
            branch (str): The head branch.
            base (str): The base branch.
            title (str): The title.
            body (str): The description.
            draft (bool): Whether it opens as a draft.

        Returns:
            Union[PullRequest, Degradation]: The pull request.
        """
        return await self.reader.open_pull_request(branch, base, title, body, draft)

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Read one pull request with its build statuses.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[PullRequest, Degradation]: The pull request, with its checks.
        """
        pull = await self.reader.read_pull_request(number)
        checks = await self.reader.checks_of_pull_request(number)
        self.logger.debug("Read %d checks of the pull request %d.", len(checks), number)
        return pull.model_copy(update={"checks": checks})

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        """List the pull requests in one state.

        Args:
            state (PullRequestState): The state to list.

        Returns:
            Union[List[PullRequest], Degradation]: The pull requests.
        """
        return await self.reader.pull_requests_in_state(state)

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        """Report that Bitbucket pull requests have no labels.

        Args:
            name (str): The label name.
            colour (str): The label colour.

        Returns:
            Optional[Degradation]: The degradation.
        """
        return self._degraded("ensure_label")

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        """Report that Bitbucket pull requests have no labels.

        Args:
            number (int): The number of the pull request.
            label (str): The label name.

        Returns:
            Optional[Degradation]: The degradation.
        """
        return self._degraded("label_pull_request")

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        """Report that Bitbucket has no automerge, and name the mechanism left.

        Args:
            number (int): The number of the pull request.

        Returns:
            Optional[Degradation]: The degradation.
        """
        return self._degraded("enable_automerge")

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        """Read the build statuses of a reference.

        Args:
            ref (str): The branch or the commit.

        Returns:
            Union[List[CheckRun], Degradation]: The checks.
        """
        return await self.reader.checks_of_ref(ref)

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        """Read the restrictions of a branch.

        Args:
            branch (str): The branch.

        Returns:
            Union[BranchProtection, Degradation]: The protection, or the degradation when the token may not read it.
        """
        try:
            return await self.reader.read_protection(branch)
        except SEGitHostUnauthorizedError:
            return self._degraded("read_branch_protection")

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        """List the approvals of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[List[Approval], Degradation]: The approvals.
        """
        return await self.reader.approvals_of(number)

    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]:
        """List the comments of a pull request.

        Args:
            number (int): The number of the pull request.
            since (Optional[datetime]): Only the comments posted or changed at or after it, every one when ``None``.

        Returns:
            Union[List[ReviewComment], Degradation]: The comments, sorted by posting date then id.
        """
        comments = self._comments_since(await self.reader.comments_of(number), since)
        self.logger.info("Listed %d comments of the pull request %d.", len(comments), number)
        return comments

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        """Answer one comment in its thread, which is never resolved.

        Args:
            number (int): The number of the pull request.
            comment (ReviewComment): The comment answered.
            body (str): The text of the answer.

        Returns:
            Union[ReviewComment, Degradation]: The posted answer, in the thread of the comment.
        """
        posted = await self.reader.reply(number, comment, body)
        self.logger.info("Answered a comment of the pull request %d.", number)
        return posted

    async def milestones(self) -> Union[List[str], Degradation]:
        """Report that Bitbucket has no milestones.

        Returns:
            Union[List[str], Degradation]: The degradation.
        """
        return self._degraded("milestones")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Report that Bitbucket has no milestones.

        Args:
            name (str): The milestone name.

        Returns:
            Optional[Degradation]: The degradation.
        """
        return self._degraded("close_milestone")

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        """Report that the issue goes to the project-management tool.

        Args:
            title (str): The title.
            body (str): The description.
            labels (List[str]): The labels to put on it.

        Returns:
            Union[GitIssue, Degradation]: The degradation.
        """
        return self._degraded("create_issue")

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        """Report that this adapter starts no pipeline.

        Args:
            run (WorkflowRun): The run to follow.

        Returns:
            Union[WorkflowRun, Degradation]: The degradation.
        """
        return self._degraded("follow_run")
