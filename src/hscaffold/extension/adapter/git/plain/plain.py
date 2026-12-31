from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Set, Union

# First-party imports
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.git.plain.account.account import PlainAccount
from hscaffold.extension.adapter.git.plain.repository.repository import PlainRepository
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError, SEGitHostUnreachableError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class PlainGitAdapter(GitHostAdapter):
    """Git host adapter for plain Git, with every hosting feature off (REQ-T03-05).

    Attributes:
        ID (ClassVar[str]): The ``git.host`` value, ``plain``.
        CAPABILITIES (ClassVar[FrozenSet[GitHostCapability]]): No capability: every hosting feature is off.
        FEATURES (ClassVar[Dict[str, str]]): The feature of the operations no capability stands for.
        INSTEAD (ClassVar[str]): What to do instead of a hosting operation.
        NO_REMOTE (ClassVar[str]): The reason a push has nowhere to go.
        ADD_REMOTE (ClassVar[str]): What to do when the repository has no remote.
        config (GitConfig): The Git configuration.
        caller (GitCaller): Who calls the adapter.
        root (Path): The repository folder.
        repository (PlainRepository): The Git commands of the repository.
        account (PlainAccount): The account of the person who stated who they are.
        reported_features (Set[str]): The features already reported at ``INFO`` on this instance.
        logger (Logger): Logger of the adapter.

    Notes:
        - **No hosting call is made and no network connection is opened but to the Git remote.**
        - Building the adapter runs no Git and reads no file.
        - The current account is the stated handle of the personal settings, never ``git config``.
    """

    ID: ClassVar[str] = "plain"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset()
    FEATURES: ClassVar[Dict[str, str]] = {
        "check_access": "accounts",
        "merge_pull_request": "pull-requests",
        "milestones": "milestones",
        "close_milestone": "milestones",
        "create_release": "releases",
    }
    INSTEAD: ClassVar[str] = "Do it by hand: plain Git has no hosting features."
    NO_REMOTE: ClassVar[str] = "The repository has no remote: nothing is pushed."
    ADD_REMOTE: ClassVar[str] = "Add a remote with git remote add origin <address>, then publish the branch again."

    def __init__(
        self,
        config: GitConfig,
        caller: GitCaller = GitCaller.AGENT,
        root: Optional[Path] = None,
        executable: str = "git",
        settings: Optional[PersonalSettingsFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter.

        Args:
            config (GitConfig): The Git configuration.
            caller (GitCaller): Who calls the adapter.
            root (Optional[Path]): The repository folder, the current folder when ``None``.
            executable (str): The Git executable.
            settings (Optional[PersonalSettingsFile]): The personal settings, the machine's by default.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(config, caller)
        self.root = root if root is not None else Path.cwd()
        self.repository = PlainRepository(self.root, executable)
        self.account = PlainAccount(self.root, settings)
        self.reported_features: Set[str] = set()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _resolve(self, name: str, remote: Optional[str]) -> Optional[str]:
        """Resolve a branch name to its local ref, else to its remote ref.

        Args:
            name (str): The branch name.
            remote (Optional[str]): The remote, ``None`` when there is none.

        Returns:
            Optional[str]: The ref that exists, or ``None`` when neither does.
        """
        if await self.repository.has_ref(name):
            self.logger.debug("Branch %s found locally.", name)
            return name
        if remote is not None and await self.repository.has_ref(f"{remote}/{name}"):
            self.logger.debug("Branch %s found on the remote %s.", name, remote)
            return f"{remote}/{name}"
        self.logger.debug("Branch %s found nowhere.", name)
        return None

    async def _require(self, name: str, remote: Optional[str]) -> str:
        """Resolve a branch name, or refuse when it is nowhere.

        Args:
            name (str): The branch name.
            remote (Optional[str]): The remote, ``None`` when there is none.

        Returns:
            str: The ref that exists.

        Raises:
            SEGitHostNotFoundError: When the branch is neither local nor on a remote.
        """
        ref = await self._resolve(name, remote)
        if ref is None:
            self.logger.error("The branch %s is neither local nor on a remote.", name)
            raise SEGitHostNotFoundError(
                self.ID,
                "is_merged",
                f"The branch {name!r} is neither local nor on a remote.",
                "Fetch the branch, then check again.",
            )
        return ref

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        """Push one branch to the remote, when there is one.

        Args:
            branch (str): The branch to push.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch, or the degradation when there is no remote.
        """
        remote = await self.repository.remote()
        if remote is None:
            return self.degrade("push_branch", self.NO_REMOTE, self.ADD_REMOTE)
        self.logger.info("Pushing the branch %s to %s.", branch, remote)
        return await self.repository.push(branch, remote)

    async def _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]:
        """Push one branch with a lease to the remote, when there is one.

        Args:
            branch (str): The branch to push.
            lease (str): The commit the remote branch must still be at.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch, or the degradation when there is no remote.
        """
        remote = await self.repository.remote()
        if remote is None:
            return self.degrade("push_branch", self.NO_REMOTE, self.ADD_REMOTE)
        self.logger.info("Pushing the branch %s to %s with a lease.", branch, remote)
        return await self.repository.push(branch, remote, lease)

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        """Delete one branch on the remote, when there is one.

        Args:
            name (str): The branch to delete.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation when there is no remote.
        """
        remote = await self.repository.remote()
        if remote is None:
            return self.degrade(
                "delete_branch",
                "The repository has no remote: nothing is deleted.",
                f"Delete the local branch with git branch -d {name}.",
            )
        await self.repository.delete(name, remote)
        self.logger.info("Deleted the branch %s on %s.", name, remote)
        return None

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Answer that merging a pull request is off.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[PullRequest, Degradation]: The off degradation.
        """
        return self.off("merge_pull_request")

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        """Answer that setting a branch protection is off.

        Args:
            branch (str): The branch.
            rules (BranchProtection): The rules to set.

        Returns:
            Optional[Degradation]: The off degradation.
        """
        return self.off("set_branch_protection")

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        """Answer that starting a workflow is off.

        Args:
            name (str): The workflow name.
            ref (str): The reference to run it on.
            inputs (Dict[str, str]): The workflow inputs.

        Returns:
            Union[WorkflowRun, Degradation]: The off degradation.
        """
        return self.off("start_workflow")

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        """Answer that creating a release is off.

        Args:
            tag (str): The tag of the release.
            notes (str): The release notes.

        Returns:
            Optional[Degradation]: The off degradation.
        """
        return self.off("create_release")

    async def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]:
        """Answer that creating a release is off, so no file is attached.

        Args:
            tag (str): The tag of the release.
            assets (List[Path]): The files left where they are.

        Returns:
            Optional[Degradation]: The off degradation.
        """
        return self.off("create_release")

    ############################
    # Publicly Exposed Methods #
    ############################

    def feature(self, operation: str) -> str:
        """Give the hosting feature an operation belongs to.

        Args:
            operation (str): The operation.

        Returns:
            str: The capability value, else the pinned feature, else the operation itself.
        """
        return next(
            (
                capability.value
                for capability, operations in self.CAPABILITY_OPERATIONS.items()
                if operation in operations
            ),
            self.FEATURES.get(operation, operation),
        )

    def off(self, operation: str, instead: Optional[str] = None) -> Degradation:
        """Report an operation whose hosting feature is off.

        Args:
            operation (str): The operation.
            instead (Optional[str]): What to do instead, ``INSTEAD`` when ``None``.

        Returns:
            Degradation: The off degradation.

        Notes:
            - It logs at ``INFO`` the first time a feature is met on this instance, at ``DEBUG`` after, and never
              calls ``degrade``, which logs a warning.
        """
        feature = self.feature(operation)
        if feature in self.reported_features:
            self.logger.debug("The hosting feature %s is off, for %s.", feature, operation)
        else:
            self.reported_features.add(feature)
            self.logger.info("The hosting feature %s is off, for %s.", feature, operation)
        return Degradation(
            operation=operation,
            reason=f"The hosting feature {feature} is off: the Git host is plain Git.",
            instead=instead or self.INSTEAD,
            off=True,
        )

    def merge_instructions(self, branch: str) -> str:
        """Tell a person how to merge a branch by hand.

        Args:
            branch (str): The branch to merge.

        Returns:
            str: The steps.
        """
        return (
            f"The host has no pull request: a person merges {branch} into {self.config.development_branch}. "
            f"Type git switch {self.config.development_branch}, then git merge --no-ff {branch}, then git push."
        )

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        """Answer that issue forms are off.

        Returns:
            Union[List[PipelineFile], Degradation]: The off degradation.
        """
        return self.off("issue_form_files")

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        """Answer that the pipeline is off: plain Git has none (REQ-T03-06).

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            Union[List[PipelineFile], Degradation]: The off degradation.
        """
        return self.off("pipeline_files")

    async def base_branch(self) -> str:
        """Give the branch a feature branch is merged into.

        Returns:
            str: The development branch when the repository has it, else the main branch.

        Raises:
            SEGitHostNotFoundError: When the repository has neither.
        """
        remote = await self.repository.remote()
        for name in (self.config.development_branch, self.config.main_branch):
            if await self._resolve(name, remote) is not None:
                self.logger.debug("The base branch is %s.", name)
                return name
        self.logger.error(
            "The repository has neither %s nor %s.", self.config.development_branch, self.config.main_branch
        )
        raise SEGitHostNotFoundError(
            self.ID,
            "base_branch",
            "The repository has neither the development branch nor the main branch.",
            "Create one of them, or fetch it from the remote.",
        )

    async def is_merged(self, branch: str, base: Optional[str] = None) -> bool:
        """Tell whether a branch is merged into its base.

        Args:
            branch (str): The branch.
            base (Optional[str]): The base, ``base_branch()`` when ``None``.

        Returns:
            bool: ``True`` when the branch is an ancestor of the base.

        Raises:
            SEGitHostNotFoundError: When the branch or the base is in neither place.
        """
        base_name = base if base is not None else await self.base_branch()
        remote = await self.repository.remote()
        branch_ref = await self._require(branch, remote)
        base_ref = await self._require(base_name, remote)
        self.logger.debug("Checking whether %s is an ancestor of %s.", branch_ref, base_ref)
        return await self.repository.is_ancestor(branch_ref, base_ref)

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        """List the branches of the repository.

        Returns:
            Union[List[GitBranch], Degradation]: The remote branches, else the local ones.
        """
        remote = await self.repository.remote()
        if remote is None:
            return await self.repository.branches(None)
        try:
            return await self.repository.branches(remote)
        except SEGitHostUnreachableError as error:
            self.logger.warning("The remote %s is unreachable: %s", remote, type(error).__name__)
            return await self.repository.branches(None)

    async def check_access(self) -> Union[GitAccess, Degradation]:
        """Answer that the access check is off.

        Returns:
            Union[GitAccess, Degradation]: The off degradation.
        """
        return self.off("check_access")

    async def current_account(self) -> Union[GitAccount, Degradation]:
        """Give the account of the person who stated who they are.

        Returns:
            Union[GitAccount, Degradation]: The stated account, else the off degradation telling how to state it.
        """
        account = self.account.read()
        if account is not None:
            self.logger.debug("The current account is the stated one.")
            return account
        self.logger.debug("No account is stated.")
        return self.off(
            "current_account", "State who you are once: hscaffold whoami --set <handle>, an id of team.people."
        )

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        """Answer that accounts are off.

        Args:
            handle (str): The handle to look for.

        Returns:
            Optional[Union[GitAccount, Degradation]]: The off degradation.
        """
        return self.off("find_account")

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        """Answer that pull requests are off, with the merge instructions.

        Args:
            branch (str): The head branch.

        Returns:
            Optional[Union[PullRequest, Degradation]]: The off degradation.
        """
        return self.off("find_pull_request", self.merge_instructions(branch))

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        """Answer that pull requests are off, with the merge instructions.

        Args:
            branch (str): The head branch.
            base (str): The base branch.
            title (str): The title.
            body (str): The description.
            draft (bool): Whether it opens as a draft.

        Returns:
            Union[PullRequest, Degradation]: The off degradation.
        """
        return self.off("open_pull_request", self.merge_instructions(branch))

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Answer that pull requests are off.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[PullRequest, Degradation]: The off degradation.
        """
        return self.off("get_pull_request")

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        """Answer that pull requests are off.

        Args:
            state (PullRequestState): The state to list.

        Returns:
            Union[List[PullRequest], Degradation]: The off degradation.
        """
        return self.off("list_pull_requests")

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        """Answer that labels are off.

        Args:
            name (str): The label name.
            colour (str): The label colour.

        Returns:
            Optional[Degradation]: The off degradation.
        """
        return self.off("ensure_label")

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        """Answer that labels are off.

        Args:
            number (int): The number of the pull request.
            label (str): The label name.

        Returns:
            Optional[Degradation]: The off degradation.
        """
        return self.off("label_pull_request")

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        """Answer that automerge is off.

        Args:
            number (int): The number of the pull request.

        Returns:
            Optional[Degradation]: The off degradation.
        """
        return self.off("enable_automerge")

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        """Answer that check status is off.

        Args:
            ref (str): The branch, tag or commit.

        Returns:
            Union[List[CheckRun], Degradation]: The off degradation.
        """
        return self.off("check_status")

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        """Answer that branch protection is off.

        Args:
            branch (str): The branch.

        Returns:
            Union[BranchProtection, Degradation]: The off degradation.
        """
        return self.off("read_branch_protection")

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        """Answer that approvals are off.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[List[Approval], Degradation]: The off degradation.
        """
        return self.off("approvals")

    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]:
        """Answer that review comments are off.

        Args:
            number (int): The number of the pull request.
            since (Optional[datetime]): Only the comments posted or changed at or after it, every one when ``None``.

        Returns:
            Union[List[ReviewComment], Degradation]: The off degradation.
        """
        return self.off("review_comments")

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        """Answer that replying to a review comment is off.

        Args:
            number (int): The number of the pull request.
            comment (ReviewComment): The comment answered.
            body (str): The text of the answer.

        Returns:
            Union[ReviewComment, Degradation]: The off degradation.
        """
        return self.off("reply_to_comment")

    async def milestones(self) -> Union[List[str], Degradation]:
        """Answer that milestones are off.

        Returns:
            Union[List[str], Degradation]: The off degradation.
        """
        return self.off("milestones")

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Answer that milestones are off.

        Args:
            name (str): The milestone name.

        Returns:
            Optional[Degradation]: The off degradation.
        """
        return self.off("close_milestone")

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        """Answer that issues are off.

        Args:
            title (str): The title.
            body (str): The description.
            labels (List[str]): The labels to put on it.

        Returns:
            Union[GitIssue, Degradation]: The off degradation.
        """
        return self.off("create_issue")

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        """Answer that workflows are off.

        Args:
            run (WorkflowRun): The run to follow.

        Returns:
            Union[WorkflowRun, Degradation]: The off degradation.
        """
        return self.off("follow_run")

    async def release_assets(self, tag: str) -> Union[List[str], Degradation]:
        """Answer that the files of a release are off.

        Args:
            tag (str): The tag of the release.

        Returns:
            Union[List[str], Degradation]: The off degradation.
        """
        return self.off("release_assets")

    async def secret_exists(self, name: str) -> Union[bool, Degradation]:
        """Answer that the CI secrets are off: none is read.

        Args:
            name (str): The name of the secret or variable.

        Returns:
            Union[bool, Degradation]: The off degradation.
        """
        return self.off("secret_exists")
