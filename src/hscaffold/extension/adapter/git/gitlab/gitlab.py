from __future__ import annotations

# Standard library imports
import re
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union
from urllib.parse import quote

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.extension.adapter.git.gitlab.client.client import GitLabApi
from hscaffold.extension.adapter.git.gitlab.reader.reader import GitLabReader
from hscaffold.extension.adapter.git.gitlab.release.release import GitLabRelease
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
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
)
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class GitLabAdapter(GitHostAdapter):
    """Git host adapter for GitLab, gitlab.com or a self-managed instance (I-T03-01, REQ-T03-03).

    Attributes:
        ID (ClassVar[str]): The ``git.host`` value of the adapter.
        DISPLAY_NAME (ClassVar[str]): The name of the host as a person reads it.
        REMOTE_HOSTS (ClassVar[Tuple[str, ...]]): The host names of the remotes the adapter claims.
        CI_PATHS (ClassVar[Tuple[str, ...]]): The glob patterns of the CI files, relative to the project root.
        CI_FLAG (ClassVar[str]): The environment variable the host's CI sets in a run.
        CI_ACTOR (ClassVar[str]): The variable that holds the actor of the run.
        CAPABILITIES (ClassVar[FrozenSet[GitHostCapability]]): Every capability.
        NEEDED_SCOPES (ClassVar[Tuple[str, ...]]): The scopes the token needs.
        ISSUE_TEMPLATES (ClassVar[Tuple[str, ...]]): The issue templates the adapter ships.
        DEGRADED_OPERATIONS (ClassVar[Tuple[str, ...]]): The operations that may return a degradation.
        ISSUE_FOLDER (ClassVar[str]): The folder of the issue templates in a project.
        PIPELINE_PATH (ClassVar[str]): The path of the pipeline file in a project.
        PIPELINE_TEMPLATE (ClassVar[str]): The template of the pipeline file, below the adapter's templates.
        api (GitLabApi): The HTTP client of the GitLab REST API.
        reader (GitLabReader): The reader of GitLab's answers.
        git (GitProcess): The Git runner of a push.
        logger (Logger): Logger of the adapter.

    Notes:
        - **The token never appears in a log, an answer or an error.**
        - Merge requests are the pull requests, and merge when the pipeline succeeds is the automerge.
        - A degradation makes no network call.
    """

    ID: ClassVar[str] = "gitlab"
    DISPLAY_NAME: ClassVar[str] = "GitLab"
    REMOTE_HOSTS: ClassVar[Tuple[str, ...]] = ("gitlab.com",)
    CI_PATHS: ClassVar[Tuple[str, ...]] = (".gitlab-ci.yml",)
    CI_FLAG: ClassVar[str] = "GITLAB_CI"
    CI_ACTOR: ClassVar[str] = "GITLAB_USER_LOGIN"
    CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]] = frozenset(GitHostCapability)
    NEEDED_SCOPES: ClassVar[Tuple[str, ...]] = ("api",)
    ISSUE_TEMPLATES: ClassVar[Tuple[str, ...]] = ("bug", "feature")
    DEGRADED_OPERATIONS: ClassVar[Tuple[str, ...]] = (
        "check_access",
        "delete_branch",
        "enable_automerge",
        "issue_form_files",
        "read_branch_protection",
        "set_branch_protection",
    )
    ISSUE_FOLDER: ClassVar[str] = ".gitlab/issue_templates/"
    PIPELINE_PATH: ClassVar[str] = ".gitlab-ci.yml"
    PIPELINE_TEMPLATE: ClassVar[str] = "pipeline/ci.yml"

    def __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            config (GitConfig): The Git configuration.
            caller (GitCaller): Who calls the adapter.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(config, caller)
        self.logger = logger if logger else getLogger(__name__)
        self.api = GitLabApi(config.site, config.repository)
        self.reader = GitLabReader()
        self.git = GitProcess()

    ############################
    # Internal Helpers Methods #
    ############################

    def _object(self, operation: str, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that an answer is a JSON object.

        Args:
            operation (str): The operation that asks.
            value (JsonValue): The parsed answer.

        Returns:
            Dict[str, JsonValue]: The object.

        Raises:
            SEGitHostRefusedError: If the answer is no object.
        """
        if isinstance(value, dict):
            return value
        self.logger.error("GitLab answered %s with no object.", operation)
        raise SEGitHostRefusedError(
            self.ID,
            operation,
            "GitLab answered with something other than an object.",
            "Check the site and the repository in harness.yaml.",
        )

    def _first(self, operation: str, value: JsonValue) -> Optional[Dict[str, JsonValue]]:
        """Take the first object of a list answer.

        Args:
            operation (str): The operation that asks.
            value (JsonValue): The parsed answer.

        Returns:
            Optional[Dict[str, JsonValue]]: The first item, or ``None`` for an empty list.
        """
        if isinstance(value, list) and value:
            return self._object(operation, value[0])
        self.logger.debug("GitLab gave no item for %s.", operation)
        return None

    def _path(self, operation: str, path: str = "") -> str:
        """Build a path below the project.

        Args:
            operation (str): The operation that asks.
            path (str): The path below the project.

        Returns:
            str: The path.
        """
        return self.api.project_path(operation, path)

    def _text(self, value: JsonValue) -> str:
        """Read a JSON value as text.

        Args:
            value (JsonValue): The value.

        Returns:
            str: The text, empty when the value is no string.
        """
        return value if isinstance(value, str) else ""

    async def _read_account(self) -> GitAccount:
        """Read the account the token belongs to.

        Returns:
            GitAccount: The account.
        """
        operation = "current_account"
        account = self.reader.to_account(self._object(operation, await self.api.get(operation, "/user")))
        self.logger.debug("The token belongs to %s.", account.login)
        return account

    async def _jobs_of(self, operation: str, pipeline_id: JsonValue) -> List[CheckRun]:
        """Read the jobs of one pipeline as checks.

        Args:
            operation (str): The operation that asks.
            pipeline_id (JsonValue): The id of the pipeline.

        Returns:
            List[CheckRun]: The checks.
        """
        jobs = await self.api.get_all(operation, self._path(operation, f"/pipelines/{pipeline_id}/jobs"))
        self.logger.debug("Read %d jobs of the pipeline %s.", len(jobs), pipeline_id)
        return self.reader.to_checks(jobs)

    async def _notes_of(self, number: int) -> List[Approval]:
        """Read the approvals of one merge request from its notes.

        Args:
            number (int): The number of the merge request.

        Returns:
            List[Approval]: The approvals.
        """
        operation = "approvals"
        notes = await self.api.get_all(
            operation,
            self._path(operation, f"/merge_requests/{number}/notes"),
            {"sort": "asc", "order_by": "created_at"},
        )
        self.logger.debug("Read %d notes of the merge request %d.", len(notes), number)
        return self.reader.to_approvals(notes)

    async def _optional(self, operation: str, path: str) -> JsonValue:
        """Read a resource that GitLab may not give.

        Args:
            operation (str): The operation that asks.
            path (str): The path below the API.

        Returns:
            JsonValue: The answer, ``None`` when GitLab has none or refuses.
        """
        try:
            return await self.api.get(operation, path)
        except (SEGitHostNotFoundError, SEGitHostRefusedError):
            self.logger.debug("GitLab has no %s for %s.", path, operation)
            return None

    async def _push_branch(self, branch: str) -> Union[GitBranch, Degradation]:
        """Push one branch through Git.

        Args:
            branch (str): The branch to push.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch.

        Raises:
            SEGitHostRefusedError: If Git refuses the push.
        """
        operation = "push_branch"
        self.logger.debug("Pushing the branch %s.", branch)
        try:
            await self.git.call(["push", "--set-upstream", "origin", branch], Path.cwd())
            commit = await self.git.call(["rev-parse", branch], Path.cwd())
        except SEGitError as error:
            self.logger.error("Git refused to push the branch %s.", branch)
            raise SEGitHostRefusedError(
                self.ID, operation, error.cause, "Fix the Git problem, then push the branch again."
            ) from error
        self.logger.info("Pushed the branch %s.", branch)
        return GitBranch(name=branch, commit=commit.strip())

    async def _push_branch_with_lease(self, branch: str, lease: str) -> Union[GitBranch, Degradation]:
        """Push one branch through Git, only while the remote branch is still at the lease.

        Args:
            branch (str): The branch to push.
            lease (str): The commit the remote branch must still be at.

        Returns:
            Union[GitBranch, Degradation]: The pushed branch.

        Raises:
            SEGitHostRefusedError: If the remote branch moved, the push would rewrite it, or Git refuses.
            SEGitHostUnreachableError: If Git cannot start or times out.
        """
        self.logger.debug("Pushing the branch %s with a lease.", branch)
        return await self._push_with_git(Path.cwd(), branch, lease)

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        """Delete one branch.

        Args:
            name (str): The branch to delete.

        Returns:
            Optional[Degradation]: ``None`` when done or already gone, the degradation when GitLab refuses.
        """
        operation = "delete_branch"
        path = self._path(operation, f"/repository/branches/{quote(name, safe='')}")
        try:
            await self.api.delete(operation, path)
        except SEGitHostNotFoundError:
            self.logger.debug("The branch %s is already gone.", name)
            return None
        except SEGitHostRefusedError as error:
            return self.degrade(operation, error.cause, "The branch is kept: delete it on GitLab by hand.")
        self.logger.info("Deleted the branch %s.", name)
        return None

    async def _merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Merge one merge request.

        Args:
            number (int): The number of the merge request.

        Returns:
            Union[PullRequest, Degradation]: The merge request after the merge.
        """
        operation = "merge_pull_request"
        data = await self.api.put(operation, self._path(operation, f"/merge_requests/{number}/merge"), {})
        self.logger.info("Merged the merge request %d.", number)
        return self.reader.to_pull_request(self._object(operation, data), [], [])

    async def _set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        """Write the protection of one branch.

        Args:
            branch (str): The branch.
            rules (BranchProtection): The rules to set.

        Returns:
            Optional[Degradation]: The degradation naming the fields GitLab does not set, else ``None``.
        """
        operation = "set_branch_protection"
        name = quote(branch, safe="")
        path = self._path(operation, f"/protected_branches/{name}")
        body: Dict[str, JsonValue] = {"allow_force_push": rules.force_push_allowed}
        try:
            await self.api.get(operation, path)
        except SEGitHostNotFoundError:
            self.logger.debug("The branch %s is not protected yet.", branch)
            await self.api.post(operation, self._path(operation, "/protected_branches"), {"name": branch, **body})
        else:
            self.logger.debug("The branch %s is protected, its other settings are kept.", branch)
            await self.api.patch(operation, path, body)
        self.logger.info("Protected the branch %s.", branch)
        lacking: List[str] = []
        if rules.required_checks:
            lacking.append("required checks")
        if rules.required_approvals > 0:
            lacking.append("required approvals")
        if rules.signed_commits:
            lacking.append("signed commits")
        if not lacking:
            return None
        return self.degrade(
            operation,
            f"GitLab does not set {', '.join(lacking)} on a protected branch.",
            "Set them in the project's merge request approvals and push rules on GitLab.",
        )

    async def _start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        """Start a pipeline.

        Args:
            name (str): The workflow name.
            ref (str): The reference to run it on.
            inputs (Dict[str, str]): The variables of the pipeline.

        Returns:
            Union[WorkflowRun, Degradation]: The run started.
        """
        operation = "start_workflow"
        variables: List[JsonValue] = [{"key": key, "value": inputs[key]} for key in sorted(inputs)]
        data = await self.api.post(operation, self._path(operation, "/pipeline"), {"ref": ref, "variables": variables})
        self.logger.info("Started the pipeline %s on %s.", name, ref)
        return self.reader.to_run(self._object(operation, data), name)

    async def _create_release(self, tag: str, notes: str) -> Optional[Degradation]:
        """Create one release.

        Args:
            tag (str): The tag of the release.
            notes (str): The release notes.

        Returns:
            Optional[Degradation]: ``None``.
        """
        await GitLabRelease(self.api).create(tag, notes)
        self.logger.debug("The release %s is there.", tag)
        return None

    async def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]:
        """Attach files to one release, as release links to the generic package registry.

        Args:
            tag (str): The tag of the release.
            assets (List[Path]): The files to attach, one at least.

        Returns:
            Optional[Degradation]: ``None``, or the degradation that names the refused files.
        """
        self.logger.debug("Attaching %d files to the release %s.", len(assets), tag)
        return await GitLabRelease(self.api).attach(tag, assets)

    ############################
    # Publicly Exposed Methods #
    ############################

    def degradations(self) -> List[Degradation]:
        """List the degradations GitLab always has.

        Returns:
            List[Degradation]: The issue forms and the branch protection checks.
        """
        return [
            self.degrade(
                "issue_form_files",
                "GitLab issue templates are Markdown and have no form fields.",
                "The Markdown templates in .gitlab/issue_templates/ stand in.",
            ),
            self.degrade(
                "read_branch_protection",
                "GitLab names no required checks.",
                "The whole pipeline must succeed instead.",
            ),
        ]

    def issue_form_files(self) -> Union[List[PipelineFile], Degradation]:
        """Give the Markdown issue templates, which stand in for issue forms.

        Returns:
            Union[List[PipelineFile], Degradation]: The bug and feature templates.
        """
        self.logger.warning("Adapter %s degrades issue_form_files: no form fields.", self.ID)
        return [
            PipelineFile(path=f"{self.ISSUE_FOLDER}{name}.md", template=f"issue/{name}.md")
            for name in self.ISSUE_TEMPLATES
        ]

    def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]:
        """List the pipeline file of GitLab, ``.gitlab-ci.yml``.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            Union[List[PipelineFile], Degradation]: The one pipeline file.
        """
        return [PipelineFile(path=self.PIPELINE_PATH, template=self.PIPELINE_TEMPLATE)]

    async def check_access(self) -> Union[GitAccess, Degradation]:
        """Check the access the token gives.

        Returns:
            Union[GitAccess, Degradation]: The account, the scopes and the scopes needed, or the degradation.
        """
        operation = "check_access"
        account = self.reader.to_account(self._object(operation, await self.api.get(operation, "/user")))
        try:
            token = self._object(operation, await self.api.get(operation, "/personal_access_tokens/self"))
        except SEGitHostNotFoundError:
            return self.degrade(
                operation, "GitLab did not give the scopes of the token.", "Give the gitlab token the scope api."
            )
        raw = token.get("scopes")
        scopes = [scope for scope in raw if isinstance(scope, str)] if isinstance(raw, list) else []
        self.logger.info("Checked the access of %s.", account.login)
        return GitAccess(account=account, scopes=scopes, needed_scopes=list(self.NEEDED_SCOPES))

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
            Optional[Union[GitAccount, Degradation]]: The account, or ``None``.
        """
        operation = "find_account"
        found = self._first(operation, await self.api.get(operation, "/users", {"username": handle}))
        self.logger.debug("Looked for the account %s: found %s.", handle, found is not None)
        return self.reader.to_account(found) if found else None

    async def list_branches(self) -> Union[List[GitBranch], Degradation]:
        """List the branches of the repository.

        Returns:
            Union[List[GitBranch], Degradation]: The branches.
        """
        operation = "list_branches"
        items = await self.api.get_all(operation, self._path(operation, "/repository/branches"))
        branches: List[GitBranch] = []
        for item in items:
            branch = self._object(operation, item)
            commit = self._object(operation, branch["commit"])
            branches.append(GitBranch(name=self._text(branch["name"]), commit=self._text(commit["id"])))
        self.logger.debug("Listed %d branches.", len(branches))
        return branches

    async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]:
        """Find the open merge request of a branch.

        Args:
            branch (str): The source branch.

        Returns:
            Optional[Union[PullRequest, Degradation]]: The pull request, or ``None``.
        """
        operation = "find_pull_request"
        found = self._first(
            operation,
            await self.api.get(
                operation,
                self._path(operation, "/merge_requests"),
                {"source_branch": branch, "state": "opened"},
            ),
        )
        self.logger.debug("Looked for the merge request of %s: found %s.", branch, found is not None)
        return self.reader.to_pull_request(found, [], []) if found else None

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        """Open a merge request, or give the open one of the branch.

        Args:
            branch (str): The source branch.
            base (str): The target branch, never changed.
            title (str): The title.
            body (str): The description.
            draft (bool): Whether it opens as a draft.

        Returns:
            Union[PullRequest, Degradation]: The pull request.

        Raises:
            SEGitHostRefusedError: If GitLab refuses and no merge request is open for the branch.
        """
        operation = "open_pull_request"
        existing = await self.find_pull_request(branch)
        if isinstance(existing, PullRequest):
            self.logger.debug("The branch %s already has a merge request.", branch)
            return existing
        fields: Dict[str, JsonValue] = {
            "source_branch": branch,
            "target_branch": base,
            "title": "Draft: " + title if draft else title,
            "description": body,
        }
        try:
            data = await self.api.post(operation, self._path(operation, "/merge_requests"), fields)
        except SEGitHostRefusedError:
            raced = await self.find_pull_request(branch)
            if isinstance(raced, PullRequest):
                self.logger.debug("The merge request of %s was opened meanwhile.", branch)
                return raced
            self.logger.error("GitLab refused to open the merge request of %s.", branch)
            raise
        self.logger.info("Opened a merge request for the branch %s.", branch)
        return self.reader.to_pull_request(self._object(operation, data), [], [])

    async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        """Read one merge request with its checks and approvals.

        Args:
            number (int): The number of the merge request.

        Returns:
            Union[PullRequest, Degradation]: The pull request.
        """
        operation = "get_pull_request"
        data = self._object(
            operation, await self.api.get(operation, self._path(operation, f"/merge_requests/{number}"))
        )
        pipeline = data.get("head_pipeline")
        checks: List[CheckRun] = []
        if isinstance(pipeline, dict) and "id" in pipeline:
            checks = await self._jobs_of(operation, pipeline["id"])
        self.logger.debug("Read %d checks of the merge request %d.", len(checks), number)
        return self.reader.to_pull_request(data, checks, await self._notes_of(number))

    async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]:
        """List the merge requests in one state.

        Args:
            state (PullRequestState): The state to list.

        Returns:
            Union[List[PullRequest], Degradation]: The pull requests.
        """
        operation = "list_pull_requests"
        items = await self.api.get_all(
            operation, self._path(operation, "/merge_requests"), {"state": self.reader.state_query(state)}
        )
        self.logger.debug("Listed %d merge requests.", len(items))
        return [self.reader.to_pull_request(self._object(operation, item), [], []) for item in items]

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        """Create a label when the project has none of that name.

        Args:
            name (str): The label name.
            colour (str): The label colour.

        Returns:
            Optional[Degradation]: ``None``.
        """
        operation = "ensure_label"
        try:
            await self.api.get(operation, self._path(operation, f"/labels/{quote(name, safe='')}"))
        except SEGitHostNotFoundError:
            await self.api.post(
                operation, self._path(operation, "/labels"), {"name": name, "color": "#" + colour.lstrip("#")}
            )
            self.logger.info("Created the label %s.", name)
        return None

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        """Put a label on a merge request.

        Args:
            number (int): The number of the merge request.
            label (str): The label name.

        Returns:
            Optional[Degradation]: ``None``.
        """
        operation = "label_pull_request"
        await self.api.put(operation, self._path(operation, f"/merge_requests/{number}"), {"add_labels": label})
        self.logger.info("Labelled the merge request %d.", number)
        return None

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        """Merge the merge request when its pipeline succeeds.

        Args:
            number (int): The number of the merge request.

        Returns:
            Optional[Degradation]: ``None``, or the degradation when GitLab refuses.
        """
        operation = "enable_automerge"
        try:
            await self.api.put(
                operation,
                self._path(operation, f"/merge_requests/{number}/merge"),
                {"merge_when_pipeline_succeeds": True},
            )
        except SEGitHostRefusedError as error:
            return self.degrade(operation, error.cause, "Merge the merge request by hand once its pipeline succeeds.")
        self.logger.info("Set the merge request %d to merge when its pipeline succeeds.", number)
        return None

    async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]:
        """Read the jobs of the latest pipeline of a reference.

        Args:
            ref (str): A merge request number, a commit or a branch.

        Returns:
            Union[List[CheckRun], Degradation]: The checks.
        """
        operation = "check_status"
        if ref.isdigit():
            path = self._path(operation, f"/merge_requests/{ref}/pipelines")
            query: Dict[str, str] = {}
        elif re.fullmatch(r"[0-9a-fA-F]{40}", ref):
            path = self._path(operation, "/pipelines")
            query = {"sha": ref, "order_by": "id", "sort": "desc"}
        else:
            path = self._path(operation, "/pipelines")
            query = {"ref": ref, "order_by": "id", "sort": "desc"}
        latest = self._first(operation, await self.api.get(operation, path, query or None))
        if latest is None:
            self.logger.debug("No pipeline for %s.", ref)
            return []
        return await self._jobs_of(operation, latest["id"])

    async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]:
        """Read the protection of a branch.

        Args:
            branch (str): The branch.

        Returns:
            Union[BranchProtection, Degradation]: The protection, or the degradation when the token may not read it.
        """
        operation = "read_branch_protection"
        protected: Optional[Dict[str, JsonValue]] = None
        try:
            answer = await self.api.get(
                operation, self._path(operation, f"/protected_branches/{quote(branch, safe='')}")
            )
            protected = self._object(operation, answer)
        except SEGitHostNotFoundError:
            self.logger.debug("The branch %s is not protected.", branch)
        except (SEGitHostRefusedError, SEGitHostUnauthorizedError) as error:
            return self.degrade(operation, error.cause, "Read the protection in the project's settings on GitLab.")
        project = self._object(operation, await self.api.get(operation, self._path(operation)))
        rules = await self._optional(operation, self._path(operation, "/approval_rules"))
        push = await self._optional(operation, self._path(operation, "/push_rule"))
        push_rule = self._object(operation, push) if isinstance(push, dict) else ({} if push is None else None)
        approval_rules = rules if isinstance(rules, list) else None
        return self.reader.to_protection(branch, protected, project, approval_rules, push_rule)

    async def approvals(self, number: int) -> Union[List[Approval], Degradation]:
        """List the approvals of a merge request.

        Args:
            number (int): The number of the merge request.

        Returns:
            Union[List[Approval], Degradation]: The approvals.
        """
        return await self._notes_of(number)

    async def review_comments(
        self, number: int, since: Optional[datetime] = None
    ) -> Union[List[ReviewComment], Degradation]:
        """List the comments of the discussions of a merge request, but the system notes.

        Args:
            number (int): The number of the merge request.
            since (Optional[datetime]): Only the comments posted or changed at or after it, every one when ``None``.

        Returns:
            Union[List[ReviewComment], Degradation]: The comments, sorted by posting date then id.
        """
        operation = "review_comments"
        discussions = await self.api.get_all(operation, self._path(operation, f"/merge_requests/{number}/discussions"))
        comments: List[ReviewComment] = []
        for item in discussions:
            discussion = self._object(operation, item)
            thread = self._text(discussion["id"])
            notes = discussion["notes"]
            for entry in notes if isinstance(notes, list) else []:
                note = self._object(operation, entry)
                if note.get("system") is not True:
                    comments.append(self.reader.to_review_comment(thread, note))
        self.logger.debug("Read %d comments of the merge request %d.", len(comments), number)
        return self._comments_since(comments, since)

    async def reply_to_comment(
        self, number: int, comment: ReviewComment, body: str
    ) -> Union[ReviewComment, Degradation]:
        """Answer a comment in its discussion, which is never resolved.

        Args:
            number (int): The number of the merge request.
            comment (ReviewComment): The comment answered.
            body (str): The text of the answer.

        Returns:
            Union[ReviewComment, Degradation]: The posted answer.

        Raises:
            SEGitHostRefusedError: If GitLab refuses the answer.
        """
        operation = "reply_to_comment"
        thread = quote(comment.thread, safe="")
        path = self._path(operation, f"/merge_requests/{number}/discussions/{thread}/notes")
        data = await self.api.post(operation, path, {"body": body})
        self.logger.info("Answered a comment of the merge request %d.", number)
        return self.reader.to_review_comment(comment.thread, self._object(operation, data))

    async def milestones(self) -> Union[List[str], Degradation]:
        """List the titles of the active milestones.

        Returns:
            Union[List[str], Degradation]: The titles.
        """
        operation = "milestones"
        items = await self.api.get_all(operation, self._path(operation, "/milestones"), {"state": "active"})
        self.logger.debug("Listed %d milestones.", len(items))
        return [self._text(self._object(operation, item)["title"]) for item in items]

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Close one milestone.

        Args:
            name (str): The milestone title.

        Returns:
            Optional[Degradation]: ``None``.

        Raises:
            SEGitHostNotFoundError: If no milestone has that title.
        """
        operation = "close_milestone"
        found = self._first(
            operation, await self.api.get_all(operation, self._path(operation, "/milestones"), {"title": name})
        )
        if found is None:
            self.logger.error("No milestone is titled %s.", name)
            raise SEGitHostNotFoundError(
                self.ID, operation, f"No milestone is titled {name}.", "Check the title of the milestone."
            )
        await self.api.put(operation, self._path(operation, f"/milestones/{found['id']}"), {"state_event": "close"})
        self.logger.info("Closed the milestone %s.", name)
        return None

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        """Create one issue.

        Args:
            title (str): The title.
            body (str): The description.
            labels (List[str]): The labels to put on it.

        Returns:
            Union[GitIssue, Degradation]: The issue.
        """
        operation = "create_issue"
        data = self._object(
            operation,
            await self.api.post(
                operation,
                self._path(operation, "/issues"),
                {"title": title, "description": body, "labels": ",".join(labels)},
            ),
        )
        self.logger.info("Created the issue %r.", title)
        return GitIssue.model_validate({"number": data["iid"], "address": data["web_url"]})

    async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]:
        """Read the current state of a pipeline.

        Args:
            run (WorkflowRun): The run to follow.

        Returns:
            Union[WorkflowRun, Degradation]: The run.
        """
        operation = "follow_run"
        data = await self.api.get(operation, self._path(operation, f"/pipelines/{run.id}"))
        self.logger.debug("Followed the run %s.", run.id)
        return self.reader.to_run(self._object(operation, data), run.workflow)

    async def release_assets(self, tag: str) -> Union[List[str], Degradation]:
        """List the files linked to the release of a tag.

        Args:
            tag (str): The tag of the release.

        Returns:
            Union[List[str], Degradation]: The file names, sorted, none when the release does not exist.
        """
        self.logger.debug("Listing the files of the release %s.", tag)
        return await GitLabRelease(self.api).names(tag)

    async def secret_exists(self, name: str) -> Union[bool, Degradation]:
        """Say whether the project holds a CI/CD variable of a name.

        Args:
            name (str): The name of the variable.

        Returns:
            Union[bool, Degradation]: Whether GitLab has the variable.
        """
        self.logger.debug("Looking for the variable %s.", name)
        return await GitLabRelease(self.api).secret_exists(name)
