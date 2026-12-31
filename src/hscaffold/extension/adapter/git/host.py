from __future__ import annotations

# Standard library imports
import os
from abc import ABC, abstractmethod
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Awaitable, Callable, ClassVar, Dict, FrozenSet, List, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.core.git.command.command import GitCommand
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.description.description import GitHostDescription
from hscaffold.model.extension.adapter.git.enums import GitAccountKind, GitCaller, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostRefusedError,
    SEGitHostReservedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.enums import RegistryKind


class GitHostAdapter(ABC):
    """Interface of a Git host adapter (I-T03-01), with the logic every adapter shares.

    Attributes:
        INTERFACE_VERSION (ClassVar[str]): The interface version the adapter speaks.
        ID (ClassVar[str]): The ``git.host`` value of the adapter, set by each adapter.
        CAPABILITIES (ClassVar[FrozenSet[GitHostCapability]]): The capabilities the adapter implements, set by each
            adapter.
        OPERATIONS (ClassVar[Tuple[str, ...]]): The operations every adapter implements.
        RESERVED_OPERATIONS (ClassVar[Tuple[str, ...]]): The operations only a person may call.
        LONG_LIVED_OPERATIONS (ClassVar[Tuple[str, ...]]): The operations that never touch a long-lived branch.
        CAPABILITY_OPERATIONS (ClassVar[Dict[GitHostCapability, Tuple[str, ...]]]): The operations each capability
            stands for.
        CONTRACT (ClassVar[RegistryContract]): The contract the registry checks a Git host adapter against.
        DISPLAY_NAME (ClassVar[str]): The name of the host as a person reads it, empty by default.
        REMOTE_HOSTS (ClassVar[Tuple[str, ...]]): The host names of the remotes the adapter claims, none by default.
        CI_PATHS (ClassVar[Tuple[str, ...]]): The glob patterns of the CI files, relative to the project root, none by
            default.
        GIT_REMOTE (ClassVar[str]): The remote a branch is pushed to through Git.
        GIT_EXECUTABLE (ClassVar[str]): The Git executable of a push through Git.
        GIT_TIMEOUT_S (ClassVar[int]): The time one Git invocation of a push may take, in seconds.
        CI_FLAG (ClassVar[str]): The environment variable the host's CI sets in a run, empty by default.
        CI_ACTOR (ClassVar[str]): The environment variable that holds the actor of the run, empty by default.
        config (GitConfig): The Git configuration.
        caller (GitCaller): Who calls the adapter.
        logger (Logger): Logger of the adapter.

    Notes:
        - **An agent is refused a reserved operation, and nobody may push to or delete a long-lived branch.**
        - Every operation that calls the host or Git is a coroutine; describing and checking are not.
        - An operation the host cannot do returns a ``Degradation`` and never raises for that.
        - **A push with a lease never rewrites the history of the remote branch, nor opens a long-lived one.**
        - ``review_comments``, ``reply_to_comment`` and the push with a lease are optional: each degrades until an
          adapter overrides it, so the interface version does not change.
        - Attaching files to a release, ``release_assets`` and ``secret_exists`` are optional in the same way.
        - An adapter imports the engine's interfaces, never another adapter.
    """

    INTERFACE_VERSION: ClassVar[str] = "2"
    ID: ClassVar[str]
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]
    OPERATIONS: ClassVar[Tuple[str, ...]] = (
        "describe",
        "check_access",
        "current_account",
        "find_account",
        "push_branch",
        "list_branches",
        "delete_branch",
        "find_pull_request",
        "open_pull_request",
        "get_pull_request",
        "list_pull_requests",
        "ensure_label",
        "label_pull_request",
        "enable_automerge",
        "merge_pull_request",
        "check_status",
        "read_branch_protection",
        "set_branch_protection",
        "approvals",
        "review_comments",
        "reply_to_comment",
        "milestones",
        "close_milestone",
        "create_issue",
        "issue_form_files",
        "pipeline_files",
        "start_workflow",
        "follow_run",
        "create_release",
    )
    RESERVED_OPERATIONS: ClassVar[Tuple[str, ...]] = (
        "merge_pull_request",
        "set_branch_protection",
        "start_workflow",
        "create_release",
    )
    LONG_LIVED_OPERATIONS: ClassVar[Tuple[str, ...]] = ("push_branch", "delete_branch")
    CAPABILITY_OPERATIONS: ClassVar[Dict[GitHostCapability, Tuple[str, ...]]] = {
        GitHostCapability.ACCOUNTS: ("current_account", "find_account", "approvals"),
        GitHostCapability.AUTOMERGE: ("enable_automerge",),
        GitHostCapability.BRANCH_PROTECTION: ("read_branch_protection", "set_branch_protection"),
        GitHostCapability.CHECK_STATUS: ("check_status",),
        GitHostCapability.ISSUE_FORMS: ("issue_form_files", "create_issue"),
        GitHostCapability.LABELS: ("ensure_label", "label_pull_request"),
        GitHostCapability.PIPELINE: ("pipeline_files",),
        GitHostCapability.PULL_REQUESTS: (
            "find_pull_request",
            "open_pull_request",
            "get_pull_request",
            "list_pull_requests",
        ),
        GitHostCapability.REVIEW_COMMENTS: ("review_comments", "reply_to_comment"),
        GitHostCapability.WORKFLOWS: ("start_workflow", "follow_run"),
    }
    CONTRACT: ClassVar[RegistryContract] = RegistryContract(
        kind=RegistryKind.GIT_HOST,
        interface_versions=["2"],
        operations=list(OPERATIONS),
    )
    DISPLAY_NAME: ClassVar[str] = ""
    REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ()
    CI_PATHS: ClassVar[Tuple[str, ...]] = ()
    GIT_REMOTE: ClassVar[str] = "origin"
    GIT_EXECUTABLE: ClassVar[str] = "git"
    GIT_TIMEOUT_S: ClassVar[int] = 120
    CI_FLAG: ClassVar[str] = ""
    CI_ACTOR: ClassVar[str] = ""

    def __init__(
        self,
        config: GitConfig,
        caller: GitCaller = GitCaller.AGENT,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter.

        Args:
            config (GitConfig): The Git configuration.
            caller (GitCaller): Who calls the adapter.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.config = config
        self.caller = caller
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_git(self, command: GitCommand, branch: str) -> None:
        """Raise the refusal when a Git invocation exited non-zero.

        Args:
            command (GitCommand): The finished command.
            branch (str): The branch being pushed.

        Raises:
            SEGitHostRefusedError: If the exit code is not zero, with a cause that quotes Git's last non-empty error
                line.
        """
        if command.exit_code == 0:
            return
        lines = [line.strip() for line in command.stderr.decode("utf-8", errors="replace").splitlines() if line.strip()]
        last = lines[-1] if lines else "no message"
        self.logger.error("Git %s exited with %s for branch %s.", command.sub_command, command.exit_code, branch)
        raise SEGitHostRefusedError(
            self.ID,
            "push_branch",
            f"Git refused to push {branch}: {last}.",
            "Fix what Git reports, then push again.",
        )

    def _in_utc(self, moment: datetime) -> datetime:
        """Read a naive date as UTC.

        Args:
            moment (datetime): The date, with or without a time zone.

        Returns:
            datetime: The date with a time zone.
        """
        return moment if moment.utcoffset() is not None else moment.replace(tzinfo=UTC)

    def _comments_since(self, comments: List[ReviewComment], since: Optional[datetime]) -> List[ReviewComment]:
        """Keep the comments posted or changed at or after a date.

        Args:
            comments (List[ReviewComment]): The comments of a pull request.
            since (Optional[datetime]): The date, every comment being kept when ``None``.

        Returns:
            List[ReviewComment]: The kept comments, sorted by posting date then id.

        Notes:
            - A naive date on either side is read as UTC.
        """
        kept = [
            comment
            for comment in comments
            if since is None or self._in_utc(comment.changed_at or comment.posted_at) >= self._in_utc(since)
        ]
        self.logger.debug("Kept %d of %d review comments.", len(kept), len(comments))
        return sorted(kept, key=lambda comment: (self._in_utc(comment.posted_at), comment.id))

    def _host_name(self) -> str:
        """Name the host in a message to a person.

        Returns:
            str: ``DISPLAY_NAME``, or ``ID`` when it is empty.
        """
        return self.DISPLAY_NAME or self.ID

    async def _ci_account(self) -> Optional[GitAccount]:
        """Find the person who started the CI run, verified by the host.

        Returns:
            Optional[GitAccount]: The actor's account when the host knows it as a person, else ``None``.
        """
        actor = self.ci_actor()
        if actor is None:
            self.logger.debug("There is no CI actor to verify.")
            return None
        found = await self.find_account(actor)
        if isinstance(found, GitAccount) and found.kind == GitAccountKind.PERSON:
            self.logger.debug("The host verified the actor of the CI run.")
            return found
        self.logger.debug("The host gave no person for the actor of the CI run.")
        return None

    async def _verified_account(self, read: Callable[[], Awaitable[GitAccount]]) -> GitAccount:
        """Give the person behind the credential, or the verified actor of a CI run.

        Args:
            read (Callable[[], Awaitable[GitAccount]]): Reads the account the credential belongs to.

        Returns:
            GitAccount: The credential's account, or the verified actor when that is an automation or unreadable.

        Raises:
            SEGitHostRefusedError: When the credential is refused and no actor can stand in.
            SEGitHostUnauthorizedError: When the credential is refused and no actor can stand in.
        """
        try:
            account = await read()
        except (SEGitHostRefusedError, SEGitHostUnauthorizedError):
            actor = await self._ci_account()
            if actor is None:
                self.logger.error("The credential cannot read its account and no CI actor can stand in.")
                raise
            self.logger.info("The credential cannot read its account: the actor of the CI run stands in.")
            return actor
        if account.kind == GitAccountKind.AUTOMATION:
            actor = await self._ci_account()
            if actor is not None:
                self.logger.info("The credential is an automation: the actor of the CI run stands in.")
                return actor
        return account

    async def _run_git(self, folder: Path, arguments: List[str]) -> GitCommand:
        """Run one Git invocation in a folder and return it, finished.

        Args:
            folder (Path): The repository folder.
            arguments (List[str]): The arguments given to Git.

        Returns:
            GitCommand: The command, with its ``exit_code``, ``stdout`` and ``stderr`` read.

        Raises:
            SEGitHostUnreachableError: If Git cannot start or times out.
        """
        self.logger.debug("Running git %s in %s.", arguments[0], folder)
        command = GitCommandFactory(self.GIT_EXECUTABLE, arguments, folder, self.GIT_TIMEOUT_S).create()
        try:
            await command.execute()
        except SEGitError as error:
            self.logger.error("Git %s did not finish for %s.", arguments[0], self.ID)
            raise SEGitHostUnreachableError(
                self.ID,
                "push_branch",
                "Git could not run or took too long.",
                "Check that Git is installed and that the remote answers, then push again.",
            ) from error
        return command

    async def _check_lease(self, folder: Path, branch: str, lease: str) -> None:
        """Refuse a push that would not build on the commit the lease names.

        Args:
            folder (Path): The repository folder.
            branch (str): The local branch to push.
            lease (str): The commit the remote branch was at when it was read.

        Raises:
            SEGitHostRefusedError: If the lease is not an ancestor of the branch, or Git cannot tell.
            SEGitHostUnreachableError: If Git cannot start or times out.
        """
        ancestor = await self._run_git(folder, ["merge-base", "--is-ancestor", lease, branch])
        if ancestor.exit_code != 0:
            self.logger.error("Git %s exited with %s for branch %s.", "merge-base", ancestor.exit_code, branch)
            raise SEGitHostRefusedError(
                self.ID,
                "push_branch",
                f"The push would rewrite the history of the remote branch {branch}: nothing is pushed.",
                "Build on the commit read from the remote, then push again.",
            )
        self.logger.debug("Branch %s builds on the commit of the lease.", branch)

    async def _push_leased(self, folder: Path, branch: str, lease: str) -> None:
        """Push one branch only if the remote one is still at the commit the lease names.

        Args:
            folder (Path): The repository folder.
            branch (str): The local branch to push.
            lease (str): The commit the remote branch was at when it was read.

        Raises:
            SEGitHostRefusedError: If the push would rewrite the history, or Git refuses it.
            SEGitHostUnreachableError: If Git cannot start or times out.
        """
        await self._check_lease(folder, branch, lease)
        option = f"--force-with-lease=refs/heads/{branch}:{lease}"
        pushed = await self._run_git(folder, ["push", option, "--set-upstream", self.GIT_REMOTE, branch])
        if pushed.exit_code != 0:
            self.logger.error("Git %s exited with %s for branch %s.", "push", pushed.exit_code, branch)
            raise SEGitHostRefusedError(
                self.ID,
                "push_branch",
                f"The branch {branch} moved on the remote since it was read: nothing is overwritten.",
                "Read the branch again, then push again.",
            )

    async def _push_with_git(self, folder: Path, branch: str, lease: Optional[str] = None) -> GitBranch:
        """Push one branch of a folder to the remote with its upstream through Git, and read its commit.

        Args:
            folder (Path): The repository folder.
            branch (str): The local branch to push.
            lease (Optional[str]): The commit the remote branch must still be at, no condition when ``None``.

        Returns:
            GitBranch: The branch with the commit it points to.

        Raises:
            SEGitHostRefusedError: If the push or the read of the commit exits non-zero, or the push with a lease
                would rewrite the history.
            SEGitHostUnreachableError: If Git cannot start or times out.

        Notes:
            - **It never judges whether a branch is long-lived**: ``push_branch`` refuses that before it.
        """
        if lease is None:
            pushed = await self._run_git(folder, ["push", "--set-upstream", self.GIT_REMOTE, branch])
            self._check_git(pushed, branch)
        else:
            await self._push_leased(folder, branch, lease)
        read = await self._run_git(folder, ["rev-parse", branch])
        self._check_git(read, branch)
        commit = read.stdout.decode("utf-8", errors="replace").strip()
        self.logger.info("Pushed %s at %s to %s.", branch, commit, self.GIT_REMOTE)
        return GitBranch(name=branch, commit=commit)

    async def _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]:
        """Push one branch with a lease. Called once the guard passes, and overridden by the adapters that can.

        Args:
            branch (str): The branch to push.
            lease (str): The commit the remote branch must still be at.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch, or the degradation, which by default pushes nothing.
        """
        return self.degrade(
            "push_branch",
            f"The adapter {self.ID} cannot push with a lease.",
            "Nothing is pushed: push once the remote branch is checked.",
        )

    @abstractmethod
    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        """Push one branch. Called once the guard passes.

        Args:
            branch (str): The branch to push.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch, or the degradation.
        """

    @abstractmethod
    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        """Delete one branch. Called once the guard passes.

        Args:
            name (str): The branch to delete.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation.
        """

    @abstractmethod
    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Merge one pull request. Called once the guard passes.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[PullRequest, Degradation]: The merged pull request, or the degradation.
        """

    @abstractmethod
    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        """Set the protection of one branch. Called once the guard passes.

        Args:
            branch (str): The branch.
            rules (BranchProtection): The rules to set.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation.
        """

    @abstractmethod
    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        """Start one workflow. Called once the guard passes.

        Args:
            name (str): The workflow name.
            ref (str): The reference to run it on.
            inputs (Dict[str, str]): The workflow inputs.

        Returns:
            Union[WorkflowRun, Degradation]: The run, or the degradation.
        """

    @abstractmethod
    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        """Create one release. Called once the guard passes.

        Args:
            tag (str): The tag of the release.
            notes (str): The release notes.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation.
        """

    async def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]:
        """Attach files to one release. Called once the guard passes and there is a file to attach.

        Args:
            tag (str): The tag of the release.
            assets (List[Path]): The files to attach, one at least.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation, which is the default.
        """
        self.logger.debug("Adapter %s leaves %d file(s) to a person.", self.ID, len(assets))
        names = ", ".join(asset.name for asset in assets)
        return self.degrade(
            "create_release",
            f"{self._host_name()} attaches no file to a release.",
            f"Attach {names} to the release {tag} by hand.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def ci_actor(self) -> Optional[str]:
        """Read the actor of the CI run the process is in.

        Returns:
            Optional[str]: The stripped actor, or ``None`` outside a CI run or when the run names none.
        """
        if not self.CI_FLAG or not os.environ.get(self.CI_FLAG, "").strip():
            self.logger.debug("This is not a CI run.")
            return None
        actor = os.environ.get(self.CI_ACTOR, "").strip() if self.CI_ACTOR else ""
        self.logger.debug("Read the actor of the CI run: %s.", bool(actor))
        return actor or None

    def describe(self) -> GitHostDescription:
        """Describe the adapter.

        Returns:
            GitHostDescription: Its id, interface version and capabilities, sorted by value.
        """
        return GitHostDescription(
            id=self.ID,
            interface_version=self.INTERFACE_VERSION,
            capabilities=sorted(self.CAPABILITIES, key=lambda capability: capability.value),
        )

    def claims_remote(self, host: str) -> bool:
        """Tell whether the adapter claims a remote.

        Args:
            host (str): The host name of the remote, never its address.

        Returns:
            bool: ``True`` when the host, lower-cased and stripped, is one of ``REMOTE_HOSTS`` or a sub-domain of one.
        """
        name = host.strip().lower()
        claimed = any(name == known or name.endswith("." + known) for known in self.REMOTE_HOSTS)
        self.logger.debug("Host %s claimed by %s: %s.", name, self.ID, claimed)
        return claimed

    def ci_files(self, root: Path) -> List[Path]:
        """List the CI files the adapter knows in a project.

        Args:
            root (Path): The root of the project.

        Returns:
            List[Path]: The existing files matching ``CI_PATHS``, joined to the root, sorted, without duplicates.
        """
        found = {path for pattern in self.CI_PATHS for path in root.glob(pattern) if path.is_file()}
        self.logger.debug("Found %d CI files under %s.", len(found), root)
        return sorted(found)

    def reserved_operations(self) -> List[str]:
        """Give the operations only a person may call.

        Returns:
            List[str]: A new list of the reserved operations.
        """
        return list(self.RESERVED_OPERATIONS)

    def agent_operations(self) -> List[str]:
        """Give the operations an agent may call.

        Returns:
            List[str]: The operations that are not reserved, in the order of ``OPERATIONS``.
        """
        return [operation for operation in self.OPERATIONS if operation not in self.RESERVED_OPERATIONS]

    def long_lived_branches(self) -> List[str]:
        """Give the branches that live as long as the project.

        Returns:
            List[str]: The main and the development branches.
        """
        return [self.config.main_branch, self.config.development_branch]

    def check_caller(self, operation: str) -> None:
        """Refuse an agent a reserved operation.

        Args:
            operation (str): The operation called.

        Raises:
            SEGitHostReservedError: When the operation is reserved and the caller is an agent.
        """
        if operation in self.RESERVED_OPERATIONS and self.caller == GitCaller.AGENT:
            self.logger.error("Adapter %s refuses the reserved operation %s to an agent.", self.ID, operation)
            raise SEGitHostReservedError(
                self.ID,
                operation,
                f"The operation {operation!r} is reserved to a person.",
                "Ask a person to run it.",
            )
        self.logger.debug("Adapter %s allows %s to %s.", self.ID, operation, self.caller.value)

    def check_branch(self, operation: str, branch: str) -> None:
        """Refuse any caller an operation on a long-lived branch.

        Args:
            operation (str): The operation called.
            branch (str): The branch it targets.

        Raises:
            SEGitHostReservedError: When the branch is a long-lived one.
        """
        if branch.strip() in self.long_lived_branches():
            self.logger.error("Adapter %s refuses %s on the long-lived branch %s.", self.ID, operation, branch)
            raise SEGitHostReservedError(
                self.ID,
                operation,
                f"The branch {branch!r} is a long-lived branch.",
                "Use a short-lived branch.",
            )
        self.logger.debug("Adapter %s allows %s on branch %s.", self.ID, operation, branch)

    def degrade(self, operation: str, reason: str, instead: str, off: bool = False) -> Degradation:
        """Report an operation the host cannot do.

        Args:
            operation (str): The operation that degrades.
            reason (str): Why the host cannot do it.
            instead (str): What is done instead.
            off (bool): Whether the feature is off.

        Returns:
            Degradation: The degradation to return.
        """
        self.logger.warning("Adapter %s degrades %s: %s", self.ID, operation, reason)
        return Degradation(operation=operation, reason=reason, instead=instead, off=off)

    @abstractmethod
    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        """Give the issue form files the host reads.

        Returns:
            Union[List[PipelineFile], Degradation]: The files, or the degradation.
        """

    @abstractmethod
    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        """Give the pipeline files the host runs.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            Union[List[PipelineFile], Degradation]: The files, or the degradation.
        """

    async def push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]:
        """Push one branch.

        Args:
            branch (str): The branch to push.
            lease (Optional[str]): The commit the remote branch must still be at, no condition when ``None``.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch, or the degradation.

        Raises:
            SEGitHostReservedError: When the branch is a long-lived one, with or without a lease.
        """
        self.check_branch("push_branch", branch)
        if lease is None:
            self.logger.debug("Adapter %s runs %s.", self.ID, "push_branch")
            return await self._push_branch(branch)
        self.logger.debug("Adapter %s runs %s with a lease.", self.ID, "push_branch")
        return await self._push_branch_with_lease(branch, lease.strip())

    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]:
        """List the comments of a pull request.

        Args:
            number (int): The number of the pull request.
            since (Optional[datetime]): Only the comments posted or changed at or after it, every one when ``None``.

        Returns:
            Union[List[ReviewComment], Degradation]: The comments, or the degradation, which is the default.
        """
        return self.degrade(
            "review_comments",
            f"The adapter {self.ID} cannot read the comments of a pull request.",
            "A person reads the comments on the host.",
        )

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        """Answer one comment of a pull request.

        Args:
            number (int): The number of the pull request.
            comment (ReviewComment): The comment answered.
            body (str): The text of the answer.

        Returns:
            Union[ReviewComment, Degradation]: The posted answer, or the degradation, which is the default.

        Notes:
            - An override posts the answer in ``comment.thread``, never resolves the thread, returns the answer with
              that thread, and raises ``SEGitHostRefusedError`` when the host refuses.
        """
        return self.degrade(
            "reply_to_comment",
            f"The adapter {self.ID} cannot answer a comment of a pull request.",
            "A person answers on the host.",
        )

    async def delete_branch(self, name: str) -> Optional[Degradation]:
        """Delete one branch.

        Args:
            name (str): The branch to delete.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation.

        Raises:
            SEGitHostReservedError: When the branch is a long-lived one.
        """
        self.check_branch("delete_branch", name)
        self.logger.debug("Adapter %s runs %s.", self.ID, "delete_branch")
        return await self._delete_branch(name)

    async def merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Merge one pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[PullRequest, Degradation]: The merged pull request, or the degradation.

        Raises:
            SEGitHostReservedError: When an agent calls a reserved operation.
        """
        self.check_caller("merge_pull_request")
        self.logger.debug("Adapter %s runs %s.", self.ID, "merge_pull_request")
        return await self._merge_pull_request(number)

    async def set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        """Set the protection of one branch.

        Args:
            branch (str): The branch.
            rules (BranchProtection): The rules to set.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation.

        Raises:
            SEGitHostReservedError: When an agent calls a reserved operation.
        """
        self.check_caller("set_branch_protection")
        self.logger.debug("Adapter %s runs %s.", self.ID, "set_branch_protection")
        return await self._set_branch_protection(branch, rules)

    async def start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        """Start one workflow.

        Args:
            name (str): The workflow name.
            ref (str): The reference to run it on.
            inputs (Dict[str, str]): The workflow inputs.

        Returns:
            Union[WorkflowRun, Degradation]: The run, or the degradation.

        Raises:
            SEGitHostReservedError: When an agent calls a reserved operation.
        """
        self.check_caller("start_workflow")
        self.logger.debug("Adapter %s runs %s.", self.ID, "start_workflow")
        return await self._start_workflow(name, ref, inputs)

    async def create_release(
        self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None
    ) -> Optional[Degradation]:
        """Create one release, and attach its files.

        Args:
            tag (str): The tag of the release.
            notes (str): The release notes.
            assets (Optional[Sequence[Path]]): The files to attach to the release, none when ``None`` or empty.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation of the release, else of the attachment.

        Raises:
            SEGitHostReservedError: When an agent calls a reserved operation.

        Notes:
            - The files are attached even when the release itself degrades, so the person is told of them too.
        """
        self.check_caller("create_release")
        self.logger.debug("Adapter %s runs %s.", self.ID, "create_release")
        created = await self._create_release(tag, notes)
        if not assets:
            self.logger.debug("Adapter %s has no file to attach.", self.ID)
            return created
        attached = await self._attach_assets(tag, list(assets))
        return created or attached

    async def release_assets(self, tag: str) -> Union[List[str], Degradation]:
        """List the files attached to the host's release of a tag.

        Args:
            tag (str): The tag of the release.

        Returns:
            Union[List[str], Degradation]: The file names, sorted, or the degradation, which is the default.
        """
        return self.degrade(
            "release_assets",
            f"{self._host_name()} lists no file of a release.",
            f"Check the files of the release {tag} on the host.",
        )

    async def secret_exists(self, name: str) -> Union[bool, Degradation]:
        """Say whether the host's CI holds a secret or variable of a name.

        Args:
            name (str): The exact name of the secret or variable.

        Returns:
            Union[bool, Degradation]: Whether it exists, or the degradation, which is the default.

        Notes:
            - Not reserved: it reads a name, never a value.
        """
        return self.degrade(
            "secret_exists",
            f"{self._host_name()} cannot say whether the secret {name} exists.",
            f"Check that the secret {name} exists on the host.",
        )

    @abstractmethod
    async def check_access(self) -> Union[GitAccess, Degradation]:
        """Check the access the credentials give.

        Returns:
            Union[GitAccess, Degradation]: The access, or the degradation.

        Raises:
            SEGitHostUnauthorizedError: When the credentials are refused.
        """

    @abstractmethod
    async def current_account(self) -> Union[GitAccount, Degradation]:
        """Give the account the credentials belong to.

        Returns:
            Union[GitAccount, Degradation]: The account, or the degradation.

        Raises:
            SEGitHostUnauthorizedError: When the credentials are refused.
        """

    @abstractmethod
    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        """Find an account by its handle.

        Args:
            handle (str): The handle to look for.

        Returns:
            Optional[Union[GitAccount, Degradation]]: The account, ``None`` when none matches, or the degradation.

        Raises:
            SEGitHostUnreachableError: When the host cannot be reached.
        """

    @abstractmethod
    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        """List the branches of the repository.

        Returns:
            Union[List[GitBranch], Degradation]: The branches, or the degradation.
        """

    @abstractmethod
    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        """Find the pull request of a branch.

        Args:
            branch (str): The head branch.

        Returns:
            Optional[Union[PullRequest, Degradation]]: The pull request, ``None`` when none exists, or the degradation.
        """

    @abstractmethod
    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        """Open a pull request, or give the first one of the branch.

        Args:
            branch (str): The head branch.
            base (str): The base branch.
            title (str): The title.
            body (str): The description.
            draft (bool): Whether it opens as a draft.

        Returns:
            Union[PullRequest, Degradation]: The pull request, or the degradation.

        Raises:
            SEGitHostRefusedError: When the host refuses the pull request.
        """

    @abstractmethod
    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Read one pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[PullRequest, Degradation]: The pull request, or the degradation.

        Raises:
            SEGitHostNotFoundError: When no such pull request exists.
        """

    @abstractmethod
    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        """List the pull requests in one state.

        Args:
            state (PullRequestState): The state to list.

        Returns:
            Union[List[PullRequest], Degradation]: The pull requests, or the degradation.

        Raises:
            SEGitHostUnreachableError: When the host cannot be reached.
        """

    @abstractmethod
    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        """Create a label when it is missing.

        Args:
            name (str): The label name.
            colour (str): The label colour.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation.

        Raises:
            SEGitHostRefusedError: When the host refuses the label.
        """

    @abstractmethod
    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        """Put a label on a pull request.

        Args:
            number (int): The number of the pull request.
            label (str): The label name.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation.

        Raises:
            SEGitHostRefusedError: When the host refuses the label.
        """

    @abstractmethod
    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        """Turn automerge on for a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation.
        """

    @abstractmethod
    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        """Read the checks of a reference.

        Args:
            ref (str): The branch, tag or commit.

        Returns:
            Union[List[CheckRun], Degradation]: The checks, or the degradation.
        """

    @abstractmethod
    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        """Read the protection of a branch.

        Args:
            branch (str): The branch.

        Returns:
            Union[BranchProtection, Degradation]: The protection, or the degradation.
        """

    @abstractmethod
    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        """List the approvals of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[List[Approval], Degradation]: The approvals, or the degradation.
        """

    @abstractmethod
    async def milestones(self) -> Union[List[str], Degradation]:
        """List the open milestones.

        Returns:
            Union[List[str], Degradation]: The milestone names, or the degradation.
        """

    @abstractmethod
    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Close a milestone.

        Args:
            name (str): The milestone name.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation.
        """

    @abstractmethod
    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        """Create an issue.

        Args:
            title (str): The title.
            body (str): The description.
            labels (List[str]): The labels to put on it.

        Returns:
            Union[GitIssue, Degradation]: The issue, or the degradation.
        """

    @abstractmethod
    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        """Read the current state of a workflow run.

        Args:
            run (WorkflowRun): The run to follow.

        Returns:
            Union[WorkflowRun, Degradation]: The run, or the degradation.

        Raises:
            SEGitHostNotFoundError: When the run does not exist.
        """
