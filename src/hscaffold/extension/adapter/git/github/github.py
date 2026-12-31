from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union
from urllib.parse import quote

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.extension.adapter.git.github.reader.reader import GitHubAnswer
from hscaffold.extension.adapter.git.github.release.release import GitHubRelease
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
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class GitHubAdapter(GitHostAdapter):
    """Git host adapter for GitHub, public or Enterprise Server (I-T03-01, REQ-T03-02).

    Attributes:
        ID (ClassVar[str]): The ``git.host`` value of the adapter.
        DISPLAY_NAME (ClassVar[str]): The name of the host as a person reads it.
        REMOTE_HOSTS (ClassVar[Tuple[str, ...]]): The host names of the remotes the adapter claims.
        CI_PATHS (ClassVar[Tuple[str, ...]]): The glob patterns of the CI files, relative to the project root.
        CI_FLAG (ClassVar[str]): The environment variable the host's CI sets in a run.
        CI_ACTOR (ClassVar[str]): The variable that holds the actor of the run.
        CAPABILITIES (ClassVar[FrozenSet[GitHostCapability]]): Every capability of the interface.
        PIPELINE_PATH (ClassVar[str]): The path of the CI workflow in a repository.
        PIPELINE_TEMPLATE (ClassVar[str]): The template of the CI workflow, below the adapter's templates.
        NEEDED_SCOPES (ClassVar[Tuple[str, ...]]): The token scopes the engine needs.
        AUTOMERGE_LABEL (ClassVar[str]): The default label that asks for an automatic merge.
        PERSON_LABEL (ClassVar[str]): The label of a pull request that a person must merge.
        LABEL_COLOUR (ClassVar[str]): The colour of the automerge label.
        PERSON_LABEL_COLOUR (ClassVar[str]): The colour of the label for a person.
        CI_FOLDER (ClassVar[str]): The folder of the CI workflows, which a token needs ``workflow`` to change.
        ISSUE_FORMS (ClassVar[Tuple[str, ...]]): The names of the issue forms.
        ISSUE_FOLDER (ClassVar[str]): The folder of the issue forms in a repository.
        MERGE_MUTATION (ClassVar[str]): The GraphQL document that turns native auto-merge on.
        client (GitHubClient): The REST and GraphQL client.
        answer (GitHubAnswer): The reader of GitHub's bodies.
        folder (Path): The repository folder the pushes run in.
        logger (Logger): Logger of the adapter.

    Notes:
        - **The token is read by the client from the store, and never appears in a log, an answer or an error.**
        - The reserved operations and the pushes are implemented in their hooks only, never in the public wrappers.
    """

    ID: ClassVar[str] = "github"
    DISPLAY_NAME: ClassVar[str] = "GitHub"
    REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ("github.com",)
    CI_PATHS: ClassVar[Tuple[str, ...]] = (".github/workflows/*.yml", ".github/workflows/*.yaml")
    CI_FLAG: ClassVar[str] = "GITHUB_ACTIONS"
    CI_ACTOR: ClassVar[str] = "GITHUB_ACTOR"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset(
        {
            GitHostCapability.ACCOUNTS,
            GitHostCapability.AUTOMERGE,
            GitHostCapability.BRANCH_PROTECTION,
            GitHostCapability.CHECK_STATUS,
            GitHostCapability.ISSUE_FORMS,
            GitHostCapability.LABELS,
            GitHostCapability.PIPELINE,
            GitHostCapability.PULL_REQUESTS,
            GitHostCapability.REVIEW_COMMENTS,
            GitHostCapability.WORKFLOWS,
        }
    )
    NEEDED_SCOPES: ClassVar[Tuple[str, ...]] = ("repo", "workflow")
    AUTOMERGE_LABEL: ClassVar[str] = "automerge"
    PERSON_LABEL: ClassVar[str] = "needs-person"
    LABEL_COLOUR: ClassVar[str] = "0e8a16"
    PERSON_LABEL_COLOUR: ClassVar[str] = "d93f0b"
    CI_FOLDER: ClassVar[str] = ".github/workflows/"
    PIPELINE_PATH: ClassVar[str] = ".github/workflows/ci.yml"
    PIPELINE_TEMPLATE: ClassVar[str] = "pipeline/ci.yml"
    ISSUE_FORMS: ClassVar[Tuple[str, ...]] = ("bug-report", "feature-request")
    ISSUE_FOLDER: ClassVar[str] = ".github/ISSUE_TEMPLATE/"
    MERGE_MUTATION: ClassVar[str] = (
        "mutation($id: ID!, $method: PullRequestMergeMethod!) "
        "{ enablePullRequestAutoMerge(input: {pullRequestId: $id, mergeMethod: $method}) "
        "{ pullRequest { number } } }"
    )

    def __init__(
        self,
        config: GitConfig,
        caller: GitCaller = GitCaller.AGENT,
        store: Optional[CredentialStore] = None,
        folder: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter.

        Args:
            config (GitConfig): The Git configuration.
            caller (GitCaller): Who calls the adapter.
            store (Optional[CredentialStore]): The credential store, a default one when ``None``.
            folder (Optional[Path]): The repository folder the pushes run in, the current one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(config, caller)
        self.logger = logger if logger else getLogger(__name__)
        self.client = GitHubClient(config, store)
        self.answer = GitHubAnswer()
        self.folder = folder if folder is not None else Path.cwd()

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsupported(self, error_type: type, operation: str, cause: str, action: str) -> SEGitHostError:
        """Log and build one Git host error.

        Args:
            error_type (type): The ``SEGitHost*Error`` class.
            operation (str): The operation that failed.
            cause (str): One sentence that names what went wrong.
            action (str): One sentence that says what to do next.

        Returns:
            SEGitHostError: The error to raise.
        """
        self.logger.error("GitHub operation %s failed: %s.", operation, error_type.__name__)
        built: SEGitHostError = error_type(self.ID, operation, cause, action)
        return built

    def _object(self, operation: str, data: JsonValue) -> Dict[str, JsonValue]:
        """Check that a GitHub body is an object.

        Args:
            operation (str): The operation that read it.
            data (JsonValue): The body.

        Returns:
            Dict[str, JsonValue]: The body.

        Raises:
            SEGitHostRefusedError: If the body is no object.
        """
        self.logger.debug("Checking that the answer of %s is an object.", operation)
        if not isinstance(data, dict):
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                "The GitHub answer is not an object.",
                "Check git.site and the GitHub API version, then try again.",
            )
        return data

    def _head_sha(self, operation: str, data: JsonValue) -> str:
        """Read the head commit of a pull request body.

        Args:
            operation (str): The operation that read it.
            data (JsonValue): The body of a pull request.

        Returns:
            str: The sha of the head commit.

        Raises:
            SEGitHostRefusedError: If the body holds no head sha.
        """
        self.logger.debug("Reading the head commit for %s.", operation)
        head = self._object(operation, data).get("head")
        sha = head.get("sha") if isinstance(head, dict) else None
        if not isinstance(sha, str) or not sha:
            raise self._unsupported(
                SEGitHostRefusedError,
                operation,
                "The pull request has no head commit.",
                "Check git.site and the GitHub API version, then try again.",
            )
        return sha

    def _flag(self, data: Dict[str, JsonValue], key: str) -> bool:
        """Read a boolean of a body, false when it is missing.

        Args:
            data (Dict[str, JsonValue]): The body.
            key (str): The key to read.

        Returns:
            bool: Whether the key holds true.
        """
        self.logger.debug("Reading the flag %s.", key)
        return data.get(key) is True

    def _repository(self, operation: str) -> str:
        """Give the REST path of the repository.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: ``/repos/<owner>/<name>``.
        """
        return self.client.repository_path(operation)

    def _release(self, operation: str) -> GitHubRelease:
        """Give the release operations of the repository.

        Args:
            operation (str): The operation that needs them.

        Returns:
            GitHubRelease: The release operations.
        """
        return GitHubRelease(self.client, self._repository(operation))

    def _labelled(self, pull: PullRequest, label: str) -> PullRequest:
        """Give a pull request that carries a label.

        Args:
            pull (PullRequest): The pull request.
            label (str): The label to add when it is missing.

        Returns:
            PullRequest: A copy with the label.
        """
        self.logger.debug("Adding the label %s to the pull request model.", label)
        labels = pull.labels if label in pull.labels else [*pull.labels, label]
        return pull.model_copy(update={"labels": labels})

    def _protection_body(self, rules: BranchProtection) -> Dict[str, JsonValue]:
        """Build the body of the call that sets the protection of a branch.

        Args:
            rules (BranchProtection): The rules to set.

        Returns:
            Dict[str, JsonValue]: The body.
        """
        self.logger.debug("Building the protection body of %s.", rules.branch)
        contexts: List[JsonValue] = list(rules.required_checks)
        status_checks: JsonValue = {"strict": True, "contexts": contexts} if contexts else None
        reviews: JsonValue = (
            {"required_approving_review_count": rules.required_approvals} if rules.required_approvals else None
        )
        return {
            "required_status_checks": status_checks,
            "enforce_admins": True,
            "required_pull_request_reviews": reviews,
            "restrictions": None,
            "allow_force_pushes": rules.force_push_allowed,
        }

    async def _read_account(self) -> GitAccount:
        """Read the account the token belongs to.

        Returns:
            GitAccount: The account.
        """
        body, _ = await self.client.user("current_account")
        self.logger.debug("Read the current account.")
        return self.answer.account(body)

    async def _hand_to_person(self, operation: str, number: int) -> Degradation:
        """Label a pull request for a person and say why in a comment.

        Args:
            operation (str): The operation that hands it over.
            number (int): The number of the pull request.

        Returns:
            Degradation: The degradation to return.
        """
        repository = self._repository(operation)
        await self.ensure_label(self.PERSON_LABEL, self.PERSON_LABEL_COLOUR)
        await self.client.request(
            operation, "POST", f"{repository}/issues/{number}/labels", body={"labels": [self.PERSON_LABEL]}
        )
        reason = (
            f"This pull request changes the CI files under {self.CI_FOLDER}. "
            "The token of the engine has no workflow scope, so it cannot merge them. "
            "A person reviews and merges it."
        )
        await self.client.request(operation, "POST", f"{repository}/issues/{number}/comments", body={"body": reason})
        self.logger.info("Left the pull request %d to a person.", number)
        return self.degrade(
            operation,
            "The pull request changes CI files and the token has no workflow scope.",
            "A person reviews and merges the pull request.",
        )

    async def _apply_automerge(self, pull: PullRequest, label: str) -> PullRequest:
        """Create the automerge label and put it on a pull request.

        Args:
            pull (PullRequest): The pull request.
            label (str): The automerge label.

        Returns:
            PullRequest: The pull request with the label it carries.
        """
        self.logger.debug("Putting the automerge label %s on the pull request %d.", label, pull.number)
        await self.ensure_label(label, self.LABEL_COLOUR)
        outcome = await self.label_pull_request(pull.number, label)
        applied = self.PERSON_LABEL if isinstance(outcome, Degradation) else label
        return self._labelled(pull, applied)

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        """Push one branch through Git.

        Args:
            branch (str): The branch to push.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch.
        """
        self.logger.debug("Pushing the branch %s.", branch)
        return await self._push_with_git(self.folder, branch)

    async def _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]:
        """Push one branch through Git, only if the remote one is still at the lease.

        Args:
            branch (str): The branch to push.
            lease (str): The commit the remote branch must still be at.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch.
        """
        self.logger.debug("Pushing the branch %s with a lease.", branch)
        return await self._push_with_git(self.folder, branch, lease)

    async def _reviews(self, number: int) -> List[JsonValue]:
        """Read every review of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            List[JsonValue]: The reviews, in the order of the API.
        """
        operation = "approvals"
        reviews = await self.client.pages(operation, f"{self._repository(operation)}/pulls/{number}/reviews")
        self.logger.debug("Read %d reviews of the pull request %d.", len(reviews), number)
        return reviews

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        """Delete one branch on GitHub.

        Args:
            name (str): The branch to delete.

        Returns:
            Optional[Degradation]: ``None`` when done, or the degradation when GitHub refuses.
        """
        operation = "delete_branch"
        path = f"{self._repository(operation)}/git/refs/heads/{quote(name, safe='/')}"
        try:
            await self.client.request(operation, "DELETE", path)
        except SEGitHostRefusedError:
            return self.degrade(operation, f"GitHub refused to delete the branch {name}.", "The branch is kept.")
        self.logger.info("Deleted the branch %s.", name)
        return None

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Merge one pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[PullRequest, Degradation]: The pull request after the merge.
        """
        operation = "merge_pull_request"
        await self.client.request(operation, "PUT", f"{self._repository(operation)}/pulls/{number}/merge")
        self.logger.info("Merged the pull request %d.", number)
        return await self.get_pull_request(number)

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        """Set the protection of one branch.

        Args:
            branch (str): The branch.
            rules (BranchProtection): The rules to set.

        Returns:
            Optional[Degradation]: ``None`` when done.
        """
        operation = "set_branch_protection"
        path = f"{self._repository(operation)}/branches/{quote(branch, safe='/')}/protection"
        await self.client.request(operation, "PUT", path, body=self._protection_body(rules))
        if rules.signed_commits:
            self.logger.debug("Requiring signed commits on %s.", branch)
            await self.client.request(operation, "POST", f"{path}/required_signatures")
        self.logger.info("Set the protection of the branch %s.", branch)
        return None

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        """Start one workflow and read its run.

        Args:
            name (str): The workflow file name.
            ref (str): The reference to run it on.
            inputs (Dict[str, str]): The workflow inputs.

        Returns:
            Union[WorkflowRun, Degradation]: The run, or the degradation when GitHub lists none yet.
        """
        operation = "start_workflow"
        path = f"{self._repository(operation)}/actions/workflows/{quote(name, safe='')}"
        body: JsonValue = {"ref": ref, "inputs": dict(inputs)}
        await self.client.request(operation, "POST", f"{path}/dispatches", body=body)
        query = {"branch": ref, "event": "workflow_dispatch", "per_page": "1"}
        runs = self._object(operation, await self.client.request(operation, "GET", f"{path}/runs", query=query))
        listed = runs.get("workflow_runs")
        if not isinstance(listed, list) or not listed:
            return self.degrade(
                operation,
                f"GitHub lists no run of {name} yet.",
                "Follow the run in the Actions tab of the repository.",
            )
        self.logger.info("Started the workflow %s on %s.", name, ref)
        return self.answer.workflow_run(listed[0], name)

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        """Create one release, unless it exists.

        Args:
            tag (str): The tag of the release.
            notes (str): The release notes.

        Returns:
            Optional[Degradation]: ``None`` when done.
        """
        self.logger.debug("Creating the release %s.", tag)
        await self._release("create_release").create(tag, notes)
        return None

    async def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]:
        """Attach files to one release.

        Args:
            tag (str): The tag of the release.
            assets (List[Path]): The files to attach.

        Returns:
            Optional[Degradation]: ``None`` when every file is attached, or the files a person attaches.
        """
        return await self._release("create_release").attach(tag, assets)

    ############################
    # Publicly Exposed Methods #
    ############################

    def automerge_label(self) -> str:
        """Give the label that asks for an automatic merge.

        Returns:
            str: ``git.automerge-label``, or the default label.
        """
        label = self.config.automerge_label
        self.logger.debug("The automerge label is %s.", label if label is not None else self.AUTOMERGE_LABEL)
        return label if label is not None else self.AUTOMERGE_LABEL

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        """Give the issue forms of GitHub, with no network call.

        Returns:
            Union[List[PipelineFile], Degradation]: The bug report and the feature request forms.
        """
        self.logger.debug("Giving the %d issue forms.", len(self.ISSUE_FORMS))
        return [
            PipelineFile(path=f"{self.ISSUE_FOLDER}{name}.yml", template=f"form/{name}.yml")
            for name in self.ISSUE_FORMS
        ]

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        """Give the CI workflow of GitHub, with no network call.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            Union[List[PipelineFile], Degradation]: The one workflow file.
        """
        self.logger.debug("Giving the CI workflow %s.", self.PIPELINE_PATH)
        return [PipelineFile(path=self.PIPELINE_PATH, template=self.PIPELINE_TEMPLATE)]

    async def check_access(self) -> Union[GitAccess, Degradation]:
        """Check the access the token gives.

        Returns:
            Union[GitAccess, Degradation]: The account, the scopes of the token and the scopes needed.
        """
        body, scopes = await self.client.user("check_access")
        self.logger.info("Checked the access of the GitHub token.")
        return GitAccess(account=self.answer.account(body), scopes=scopes, needed_scopes=list(self.NEEDED_SCOPES))

    async def current_account(self) -> Union[GitAccount, Degradation]:
        """Give the account the token belongs to.

        Returns:
            Union[GitAccount, Degradation]: The account.
        """
        return await self._verified_account(self._read_account)

    async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]:
        """Find an account by its handle.

        Args:
            handle (str): The handle to look for.

        Returns:
            Optional[Union[GitAccount, Degradation]]: The account, or ``None`` when GitHub has none.
        """
        try:
            body = await self.client.request("find_account", "GET", f"/users/{quote(handle, safe='')}")
        except SEGitHostNotFoundError:
            self.logger.debug("GitHub has no account %s.", handle)
            return None
        return self.answer.account(body)

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        """List the branches of the repository.

        Returns:
            Union[List[GitBranch], Degradation]: The branches, or the degradation when GitHub is unreachable.
        """
        operation = "list_branches"
        try:
            items = await self.client.pages(operation, f"{self._repository(operation)}/branches")
        except SEGitHostUnreachableError:
            return self.degrade(operation, "GitHub cannot be reached.", "Only the local branches are known.")
        self.logger.debug("Listed %d branches.", len(items))
        return [self.answer.branch(item) for item in items]

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        """Find the open pull request of a branch.

        Args:
            branch (str): The head branch.

        Returns:
            Optional[Union[PullRequest, Degradation]]: The first open pull request, or ``None``.
        """
        operation = "find_pull_request"
        repository = self._repository(operation)
        owner = repository.split("/")[2]
        query = {"state": "open", "head": f"{owner}:{branch}"}
        found = await self.client.request(operation, "GET", f"{repository}/pulls", query=query)
        if not isinstance(found, list) or not found:
            self.logger.debug("No open pull request for %s.", branch)
            return None
        return self.answer.pull_request(found[0])

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        """Open a pull request, or give the open one of the branch, with the automerge label.

        Args:
            branch (str): The head branch.
            base (str): The base branch.
            title (str): The title.
            body (str): The description.
            draft (bool): Whether it opens as a draft.

        Returns:
            Union[PullRequest, Degradation]: The pull request.
        """
        operation = "open_pull_request"
        label = self.automerge_label()
        existing = await self.find_pull_request(branch)
        if isinstance(existing, Degradation):
            return existing
        if existing is not None:
            self.logger.debug("The branch %s already has the pull request %d.", branch, existing.number)
            if existing.draft or label in existing.labels:
                return existing
            return await self._apply_automerge(existing, label)
        sent: JsonValue = {"head": branch, "base": base, "title": title, "body": body, "draft": draft}
        created = await self.client.request(operation, "POST", f"{self._repository(operation)}/pulls", body=sent)
        pull = self.answer.pull_request(created).model_copy(update={"base": base})
        self.logger.info("Opened the pull request %d for %s.", pull.number, branch)
        if draft:
            return pull
        return await self._apply_automerge(pull, label)

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Read one pull request with its checks, approvals and review state.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[PullRequest, Degradation]: The pull request.
        """
        operation = "get_pull_request"
        data = await self.client.request(operation, "GET", f"{self._repository(operation)}/pulls/{number}")
        checks = await self.check_status(self._head_sha(operation, data))
        reviews = await self._reviews(number)
        self.logger.debug("Read the pull request %d.", number)
        return self.answer.pull_request(
            data,
            checks if isinstance(checks, list) else None,
            self.answer.approvals(reviews),
            self.answer.review_state(reviews),
        )

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        """List the pull requests in one state, without their checks and approvals.

        Args:
            state (PullRequestState): The state to list.

        Returns:
            Union[List[PullRequest], Degradation]: The pull requests.
        """
        operation = "list_pull_requests"
        asked = "open" if state == PullRequestState.OPEN else "closed"
        items = await self.client.pages(operation, f"{self._repository(operation)}/pulls", {"state": asked})
        pulls = [self.answer.pull_request(item) for item in items]
        self.logger.debug("Listed %d pull requests asked as %s.", len(pulls), asked)
        return [pull for pull in pulls if pull.state == state]

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        """Create a label when it is missing.

        Args:
            name (str): The label name.
            colour (str): The label colour.

        Returns:
            Optional[Degradation]: ``None``.
        """
        operation = "ensure_label"
        repository = self._repository(operation)
        try:
            await self.client.request(operation, "GET", f"{repository}/labels/{quote(name, safe='')}")
        except SEGitHostNotFoundError:
            await self.client.request(operation, "POST", f"{repository}/labels", body={"name": name, "color": colour})
            self.logger.info("Created the label %s.", name)
            return None
        self.logger.debug("The label %s exists.", name)
        return None

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        """Put a label on a pull request, or leave it to a person when it changes CI files the token cannot merge.

        Args:
            number (int): The number of the pull request.
            label (str): The label name.

        Returns:
            Optional[Degradation]: ``None`` when labelled, or the degradation when a person takes it.
        """
        operation = "label_pull_request"
        repository = self._repository(operation)
        if label == self.automerge_label():
            files = await self.client.pages(operation, f"{repository}/pulls/{number}/files")
            touches_ci = any(
                isinstance(item, dict)
                and isinstance(item.get("filename"), str)
                and str(item["filename"]).startswith(self.CI_FOLDER)
                for item in files
            )
            if touches_ci:
                _, scopes = await self.client.user(operation)
                if "workflow" not in scopes:
                    return await self._hand_to_person(operation, number)
        await self.client.request(operation, "POST", f"{repository}/issues/{number}/labels", body={"labels": [label]})
        self.logger.info("Labelled the pull request %d with %s.", number, label)
        return None

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        """Turn automerge on for a pull request, natively or with the label.

        Args:
            number (int): The number of the pull request.

        Returns:
            Optional[Degradation]: ``None`` when native auto-merge is on, or the degradation.
        """
        operation = "enable_automerge"
        repository = self._repository(operation)
        settings = self._object(operation, await self.client.request(operation, "GET", repository))
        if not self._flag(settings, "allow_auto_merge"):
            outcome = await self.label_pull_request(number, self.automerge_label())
            instead = (
                "A person reviews and merges the pull request."
                if isinstance(outcome, Degradation)
                else "The label is on, and the project's own workflow merges once the checks pass."
            )
            return self.degrade(operation, "The repository has no native auto-merge.", instead)
        pull = self._object(operation, await self.client.request(operation, "GET", f"{repository}/pulls/{number}"))
        if self._flag(settings, "allow_merge_commit"):
            method = "MERGE"
        elif self._flag(settings, "allow_squash_merge"):
            method = "SQUASH"
        else:
            method = "REBASE"
        self.logger.debug("Enabling auto-merge of the pull request %d with %s.", number, method)
        variables: Dict[str, JsonValue] = {"id": pull.get("node_id"), "method": method}
        try:
            await self.client.graphql(operation, self.MERGE_MUTATION, variables)
        except SEGitHostRefusedError:
            return self.degrade(
                operation,
                "GitHub refused to turn auto-merge on.",
                "A person merges the pull request once the checks pass.",
            )
        self.logger.info("Turned auto-merge on for the pull request %d.", number)
        return None

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        """Read the checks of a reference, each judged by its latest run.

        Args:
            ref (str): The branch, tag or commit, or the number of a pull request.

        Returns:
            Union[List[CheckRun], Degradation]: The checks, sorted by name.
        """
        operation = "check_status"
        repository = self._repository(operation)
        target = ref
        self.logger.debug("Reading the checks of %s.", ref)
        if ref.isdigit():
            pull = await self.client.request(operation, "GET", f"{repository}/pulls/{ref}")
            target = self._head_sha(operation, pull)
        path = f"{repository}/commits/{quote(target, safe='/')}"
        runs = await self.client.request(operation, "GET", f"{path}/check-runs")
        statuses = await self.client.request(operation, "GET", f"{path}/status")
        return self.answer.check_runs(runs, statuses)

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        """Read the protection of a branch.

        Args:
            branch (str): The branch.

        Returns:
            Union[BranchProtection, Degradation]: The protection, a note when there is none, or the degradation.
        """
        operation = "read_branch_protection"
        path = f"{self._repository(operation)}/branches/{quote(branch, safe='/')}/protection"
        try:
            data = await self.client.request(operation, "GET", path)
        except SEGitHostNotFoundError:
            self.logger.info("The branch %s is not protected.", branch)
            return BranchProtection(branch=branch, notes=["The branch is not protected."])
        except SEGitHostRefusedError:
            return self.degrade(
                operation,
                f"GitHub refuses to show the protection of {branch}.",
                "A person reads it in the repository settings.",
            )
        return self.answer.protection(branch, data)

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        """List the approvals of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            Union[List[Approval], Degradation]: The latest approved review of each reviewer.
        """
        return self.answer.approvals(await self._reviews(number))

    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]:
        """List the inline and conversation comments of a pull request.

        Args:
            number (int): The number of the pull request.
            since (Optional[datetime]): Only the comments posted or changed at or after it, every one when ``None``.

        Returns:
            Union[List[ReviewComment], Degradation]: The comments, sorted by posting date then id.
        """
        operation = "review_comments"
        repository = self._repository(operation)
        query = None if since is None else {"since": self._in_utc(since).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")}
        items = await self.client.pages(operation, f"{repository}/pulls/{number}/comments", query)
        items.extend(await self.client.pages(operation, f"{repository}/issues/{number}/comments", query))
        self.logger.debug("Read %d comments of the pull request %d.", len(items), number)
        return self._comments_since([self.answer.review_comment(item) for item in items], since)

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        """Answer one comment of a pull request in its thread, which is never resolved.

        Args:
            number (int): The number of the pull request.
            comment (ReviewComment): The comment answered.
            body (str): The text of the answer.

        Returns:
            Union[ReviewComment, Degradation]: The posted answer, in the thread of the comment answered.

        Notes:
            - A conversation comment has no thread on GitHub, so its answer is a new conversation comment.
        """
        operation = "reply_to_comment"
        repository = self._repository(operation)
        if comment.path is None:
            path = f"{repository}/issues/{number}/comments"
        else:
            path = f"{repository}/pulls/{number}/comments/{quote(comment.thread, safe='')}/replies"
        posted = await self.client.request(operation, "POST", path, body={"body": body})
        self.logger.info("Answered the comment %s of the pull request %d.", comment.id, number)
        return self.answer.review_comment(posted).model_copy(update={"thread": comment.thread})

    async def milestones(self) -> Union[List[str], Degradation]:
        """List the open milestones.

        Returns:
            Union[List[str], Degradation]: The titles of the open milestones.
        """
        operation = "milestones"
        items = await self.client.pages(operation, f"{self._repository(operation)}/milestones", {"state": "open"})
        titles = [item["title"] for item in items if isinstance(item, dict) and isinstance(item.get("title"), str)]
        self.logger.debug("Listed %d open milestones.", len(titles))
        return [str(title) for title in titles]

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Close the open milestone of a title.

        Args:
            name (str): The milestone title.

        Returns:
            Optional[Degradation]: ``None`` when closed.

        Raises:
            SEGitHostNotFoundError: If no open milestone has that title.
        """
        operation = "close_milestone"
        path = f"{self._repository(operation)}/milestones"
        for item in await self.client.pages(operation, path, {"state": "open"}):
            if isinstance(item, dict) and item.get("title") == name and isinstance(item.get("number"), int):
                await self.client.request(operation, "PATCH", f"{path}/{item['number']}", body={"state": "closed"})
                self.logger.info("Closed the milestone %s.", name)
                return None
        raise self._unsupported(
            SEGitHostNotFoundError,
            operation,
            f"No open milestone is titled {name!r}.",
            "Check the milestone title.",
        )

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        """Create an issue.

        Args:
            title (str): The title.
            body (str): The description.
            labels (List[str]): The labels to put on it.

        Returns:
            Union[GitIssue, Degradation]: The issue.
        """
        operation = "create_issue"
        sent: JsonValue = {"title": title, "body": body, "labels": list(labels)}
        created = await self.client.request(operation, "POST", f"{self._repository(operation)}/issues", body=sent)
        self.logger.info("Created the issue %r.", title)
        return self.answer.issue(created)

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        """Read the current state of a workflow run.

        Args:
            run (WorkflowRun): The run to follow.

        Returns:
            Union[WorkflowRun, Degradation]: The run.
        """
        operation = "follow_run"
        data = await self.client.request(operation, "GET", f"{self._repository(operation)}/actions/runs/{run.id}")
        self.logger.debug("Read the run %s of %s.", run.id, run.workflow)
        return self.answer.workflow_run(data, run.workflow)

    async def release_assets(self, tag: str) -> Union[List[str], Degradation]:
        """List the files attached to the release of a tag.

        Args:
            tag (str): The tag of the release.

        Returns:
            Union[List[str], Degradation]: The file names, sorted, none when there is no release.
        """
        return await self._release("release_assets").names(tag)

    async def secret_exists(self, name: str) -> Union[bool, Degradation]:
        """Say whether the repository's CI holds a secret of a name.

        Args:
            name (str): The exact name of the secret.

        Returns:
            Union[bool, Degradation]: Whether GitHub finds it.
        """
        return await self._release("secret_exists").secret_exists(name)
