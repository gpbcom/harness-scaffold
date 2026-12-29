from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.enums import CheckState, GitAccountKind, PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class GitHubAnswer:
    """Read GitHub REST bodies into the engine's Git models, with no network call.

    Attributes:
        ADAPTER_ID (str): The id of the adapter, as the errors name it.
        SUCCESS_CONCLUSIONS (Tuple[str, ...]): The conclusions of a completed run that count as a success.
        SUCCESS_STATUSES (Tuple[str, ...]): The commit statuses that count as a success.
        PENDING_STATUSES (Tuple[str, ...]): The commit statuses that count as pending.
        VERDICT_STATES (Tuple[str, ...]): The review states that change what a reviewer said of a pull request.
        logger (Logger): The logger of the class.
    """

    ADAPTER_ID: ClassVar[str] = "github"
    SUCCESS_CONCLUSIONS: ClassVar[Tuple[str, ...]] = ("success", "neutral", "skipped")
    SUCCESS_STATUSES: ClassVar[Tuple[str, ...]] = ("success",)
    PENDING_STATUSES: ClassVar[Tuple[str, ...]] = ("pending",)
    VERDICT_STATES: ClassVar[Tuple[str, ...]] = ("APPROVED", "CHANGES_REQUESTED", "DISMISSED")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create one answer reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsupported(self, method: str, key: str) -> SEGitHostRefusedError:
        """Log and build the refusal for a body that lacks a key or has a wrong type.

        Args:
            method (str): The name of the method that read the body.
            key (str): The key that is missing or of a wrong type.

        Returns:
            SEGitHostRefusedError: The error to raise.
        """
        self.logger.error("The GitHub answer lacks %s, read by %s.", key, method)
        return SEGitHostRefusedError(
            self.ADAPTER_ID,
            method,
            f"The GitHub answer lacks {key}.",
            "Check git.site and the GitHub API version, then try again.",
        )

    def _object(self, data: JsonValue, method: str, key: str) -> Dict[str, JsonValue]:
        """Narrow a value to a JSON object.

        Args:
            data (JsonValue): The value.
            method (str): The name of the method that read it.
            key (str): The key the value came from.

        Returns:
            Dict[str, JsonValue]: The object.

        Raises:
            SEGitHostRefusedError: If the value is not an object.
        """
        self.logger.debug("Reading object %s for %s.", key, method)
        if not isinstance(data, dict):
            raise self._unsupported(method, key)
        return data

    def _array(self, data: JsonValue, method: str, key: str) -> List[JsonValue]:
        """Narrow a value to a JSON array.

        Args:
            data (JsonValue): The value.
            method (str): The name of the method that read it.
            key (str): The key the value came from.

        Returns:
            List[JsonValue]: The array.

        Raises:
            SEGitHostRefusedError: If the value is not an array.
        """
        self.logger.debug("Reading array %s for %s.", key, method)
        if not isinstance(data, list):
            raise self._unsupported(method, key)
        return data

    def _child(self, data: Dict[str, JsonValue], key: str, method: str) -> Dict[str, JsonValue]:
        """Read a required object under a key.

        Args:
            data (Dict[str, JsonValue]): The parent object.
            key (str): The key to read.
            method (str): The name of the method that reads it.

        Returns:
            Dict[str, JsonValue]: The child object.
        """
        return self._object(data.get(key), method, key)

    def _items(self, data: Dict[str, JsonValue], key: str, method: str) -> List[Dict[str, JsonValue]]:
        """Read a required array of objects under a key.

        Args:
            data (Dict[str, JsonValue]): The parent object.
            key (str): The key to read.
            method (str): The name of the method that reads it.

        Returns:
            List[Dict[str, JsonValue]]: The objects.
        """
        return [self._object(item, method, key) for item in self._array(data.get(key), method, key)]

    def _text(self, data: Dict[str, JsonValue], key: str, method: str) -> str:
        """Read a required string under a key.

        Args:
            data (Dict[str, JsonValue]): The parent object.
            key (str): The key to read.
            method (str): The name of the method that reads it.

        Returns:
            str: The string.

        Raises:
            SEGitHostRefusedError: If the key is missing or not a string.
        """
        self.logger.debug("Reading text %s for %s.", key, method)
        value = data.get(key)
        if not isinstance(value, str):
            raise self._unsupported(method, key)
        return value

    def _optional_text(self, data: Dict[str, JsonValue], key: str) -> Optional[str]:
        """Read an optional string under a key.

        Args:
            data (Dict[str, JsonValue]): The parent object.
            key (str): The key to read.

        Returns:
            Optional[str]: The string, ``None`` when missing, empty or not a string.
        """
        self.logger.debug("Reading optional text %s.", key)
        value = data.get(key)
        return value if isinstance(value, str) and value else None

    def _number(self, data: Dict[str, JsonValue], key: str, method: str) -> int:
        """Read a required integer under a key.

        Args:
            data (Dict[str, JsonValue]): The parent object.
            key (str): The key to read.
            method (str): The name of the method that reads it.

        Returns:
            int: The integer.

        Raises:
            SEGitHostRefusedError: If the key is missing or not an integer.
        """
        self.logger.debug("Reading number %s for %s.", key, method)
        value = data.get(key)
        if isinstance(value, bool) or not isinstance(value, int):
            raise self._unsupported(method, key)
        return value

    def _time(self, data: Dict[str, JsonValue], key: str, method: str) -> datetime:
        """Read a required ISO 8601 date under a key.

        Args:
            data (Dict[str, JsonValue]): The parent object.
            key (str): The key to read.
            method (str): The name of the method that reads it.

        Returns:
            datetime: The date, with its time zone.

        Raises:
            SEGitHostRefusedError: If the key is missing or not a date.
        """
        text = self._text(data, key, method)
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        try:
            return datetime.fromisoformat(text)
        except ValueError as error:
            self.logger.debug("Not a date for %s: %s.", key, type(error).__name__)
            raise self._unsupported(method, key) from error

    def _run_state(self, status: str, conclusion: Optional[str]) -> CheckState:
        """Map the status and conclusion of a run to a check state.

        Args:
            status (str): The status of the run.
            conclusion (Optional[str]): The conclusion of the run, if any.

        Returns:
            CheckState: ``PENDING`` until completed, then ``SUCCESS`` or ``FAILURE``.
        """
        self.logger.debug("Mapping run status %s.", status)
        if status != "completed":
            return CheckState.PENDING
        if conclusion in self.SUCCESS_CONCLUSIONS:
            return CheckState.SUCCESS
        return CheckState.FAILURE

    def _status_state(self, state: str) -> CheckState:
        """Map a commit status to a check state.

        Args:
            state (str): The commit status.

        Returns:
            CheckState: The state, ``FAILURE`` for ``failure``, ``error`` and anything unknown.
        """
        self.logger.debug("Mapping commit status %s.", state)
        if state in self.SUCCESS_STATUSES:
            return CheckState.SUCCESS
        if state in self.PENDING_STATUSES:
            return CheckState.PENDING
        return CheckState.FAILURE

    def _approval_time(self, approval: Approval) -> datetime:
        """Give the sort key of an approval.

        Args:
            approval (Approval): The approval.

        Returns:
            datetime: When it was given.
        """
        return approval.approved_at

    def _latest_runs(self, runs: JsonValue) -> Dict[str, CheckRun]:
        """Keep the latest check run of each name.

        Args:
            runs (JsonValue): The body of the check-runs call.

        Returns:
            Dict[str, CheckRun]: The latest run by check name.
        """
        latest: Dict[str, Tuple[datetime, int]] = {}
        found: Dict[str, CheckRun] = {}
        for item in self._items(self._object(runs, "check_runs", "check_runs"), "check_runs", "check_runs"):
            name = self._text(item, "name", "check_runs")
            started_at = self._time(item, "started_at", "check_runs")
            rank = (started_at, self._number(item, "id", "check_runs"))
            if name in latest and latest[name] >= rank:
                self.logger.debug("Check run %s is older than the one kept.", name)
                continue
            latest[name] = rank
            conclusion = item.get("conclusion")
            state = self._run_state(
                self._text(item, "status", "check_runs"), conclusion if isinstance(conclusion, str) else None
            )
            found[name] = CheckRun(
                name=name, state=state, address=self._optional_text(item, "html_url"), run_at=started_at
            )
        return found

    def _latest_statuses(self, statuses: JsonValue) -> Dict[str, CheckRun]:
        """Keep the latest commit status of each context.

        Args:
            statuses (JsonValue): The body of the commit status call.

        Returns:
            Dict[str, CheckRun]: The latest status by context.
        """
        found: Dict[str, CheckRun] = {}
        for item in self._items(self._object(statuses, "check_runs", "statuses"), "statuses", "check_runs"):
            name = self._text(item, "context", "check_runs")
            updated_at = self._time(item, "updated_at", "check_runs")
            kept = found.get(name)
            if kept is not None and kept.run_at is not None and kept.run_at >= updated_at:
                self.logger.debug("Status %s is older than the one kept.", name)
                continue
            state = self._status_state(self._text(item, "state", "check_runs"))
            found[name] = CheckRun(
                name=name, state=state, address=self._optional_text(item, "target_url"), run_at=updated_at
            )
        return found

    def _enabled(self, data: Dict[str, JsonValue], key: str) -> bool:
        """Read the ``enabled`` flag of a protection setting.

        Args:
            data (Dict[str, JsonValue]): The protection body.
            key (str): The setting.

        Returns:
            bool: The flag, ``False`` when missing.
        """
        self.logger.debug("Reading setting %s.", key)
        setting = data.get(key)
        return isinstance(setting, dict) and setting.get("enabled") is True

    ############################
    # Publicly Exposed Methods #
    ############################

    def account(self, data: JsonValue) -> GitAccount:
        """Read an account.

        Args:
            data (JsonValue): The body of a user.

        Returns:
            GitAccount: The account, an automation one for a bot.
        """
        self.logger.debug("Reading an account.")
        body = self._object(data, "account", "account")
        kind = GitAccountKind.AUTOMATION if self._text(body, "type", "account") == "Bot" else GitAccountKind.PERSON
        return GitAccount(
            login=self._text(body, "login", "account"), display_name=self._optional_text(body, "name"), kind=kind
        )

    def branch(self, data: JsonValue) -> GitBranch:
        """Read a branch.

        Args:
            data (JsonValue): The body of a branch.

        Returns:
            GitBranch: The branch with its last commit.
        """
        self.logger.debug("Reading a branch.")
        body = self._object(data, "branch", "branch")
        commit = self._child(body, "commit", "branch")
        return GitBranch(name=self._text(body, "name", "branch"), commit=self._text(commit, "sha", "branch"))

    def pull_request(
        self,
        data: JsonValue,
        checks: Optional[List[CheckRun]] = None,
        approvals: Optional[List[Approval]] = None,
        review_state: ReviewState = ReviewState.NONE,
    ) -> PullRequest:
        """Read a pull request.

        Args:
            data (JsonValue): The body of a pull request.
            checks (Optional[List[CheckRun]]): Its checks, none when ``None``.
            approvals (Optional[List[Approval]]): Its approvals, none when ``None``.
            review_state (ReviewState): What its reviewers said of it.

        Returns:
            PullRequest: The pull request, ``MERGED`` when it has a merge date.
        """
        self.logger.debug("Reading a pull request.")
        body = self._object(data, "pull_request", "pull_request")
        if body.get("merged_at"):
            state = PullRequestState.MERGED
        elif body.get("state") == "open":
            state = PullRequestState.OPEN
        else:
            state = PullRequestState.CLOSED
        labels = [self._text(label, "name", "pull_request") for label in self._items(body, "labels", "pull_request")]
        head = self._child(body, "head", "pull_request")
        mergeable = body.get("mergeable")
        return PullRequest(
            number=self._number(body, "number", "pull_request"),
            address=self._text(body, "html_url", "pull_request"),
            head=self._text(head, "ref", "pull_request"),
            base=self._text(self._child(body, "base", "pull_request"), "ref", "pull_request"),
            state=state,
            draft=bool(body.get("draft")),
            labels=labels,
            checks=checks if checks else [],
            approvals=approvals if approvals else [],
            head_commit=self._optional_text(head, "sha"),
            review_state=review_state,
            mergeable=mergeable if isinstance(mergeable, bool) else None,
        )

    def check_runs(self, runs: JsonValue, statuses: JsonValue) -> List[CheckRun]:
        """Read the checks of a commit, each judged by its latest run.

        Args:
            runs (JsonValue): The body of the check-runs call.
            statuses (JsonValue): The body of the commit status call.

        Returns:
            List[CheckRun]: The checks, sorted by name.
        """
        merged = self._latest_runs(runs)
        for name, status in self._latest_statuses(statuses).items():
            kept = merged.get(name)
            if kept is None or kept.run_at is None or (status.run_at is not None and status.run_at > kept.run_at):
                merged[name] = status
        self.logger.debug("Read %d checks.", len(merged))
        return [merged[name] for name in sorted(merged)]

    def approvals(self, reviews: JsonValue) -> List[Approval]:
        """Read the approvals of a pull request from its reviews.

        Args:
            reviews (JsonValue): The reviews of the pull request.

        Returns:
            List[Approval]: The latest review of each reviewer when approved, sorted by time.
        """
        latest: Dict[str, Tuple[datetime, Dict[str, JsonValue]]] = {}
        for item in self._array(reviews, "approvals", "reviews"):
            review = self._object(item, "approvals", "reviews")
            user = self._child(review, "user", "approvals")
            login = self._text(user, "login", "approvals")
            submitted_at = self._time(review, "submitted_at", "approvals")
            if login not in latest or latest[login][0] < submitted_at:
                latest[login] = (submitted_at, review)
        found = [
            Approval(account=self.account(review["user"]), approved_at=submitted_at)
            for submitted_at, review in latest.values()
            if review.get("state") == "APPROVED"
        ]
        self.logger.debug("Read %d approvals.", len(found))
        return sorted(found, key=self._approval_time)

    def review_state(self, reviews: JsonValue) -> ReviewState:
        """Read what the reviewers of a pull request said of it.

        Args:
            reviews (JsonValue): The reviews of the pull request, in the order of the API.

        Returns:
            ReviewState: ``CHANGES_REQUESTED`` when any reviewer asks for changes, else ``APPROVED`` when any
                approves, else ``NONE``.

        Notes:
            - Only the latest approval, request for changes or dismissal of each reviewer counts.
        """
        latest: Dict[str, str] = {}
        for item in self._array(reviews, "review_state", "reviews"):
            review = self._object(item, "review_state", "reviews")
            state = self._text(review, "state", "review_state")
            if state not in self.VERDICT_STATES:
                continue
            latest[self._text(self._child(review, "user", "review_state"), "login", "review_state")] = state
        self.logger.debug("Read the verdict of %d reviewers.", len(latest))
        if "CHANGES_REQUESTED" in latest.values():
            return ReviewState.CHANGES_REQUESTED
        if "APPROVED" in latest.values():
            return ReviewState.APPROVED
        return ReviewState.NONE

    def review_comment(self, data: JsonValue) -> ReviewComment:
        """Read one comment of a pull request, inline or of its conversation.

        Args:
            data (JsonValue): The body of a comment.

        Returns:
            ReviewComment: The comment, in the thread of the comment it answers, else in its own.

        Raises:
            SEGitHostRefusedError: If the body is not an object, or lacks what a comment needs.
        """
        body = self._object(data, "review_comment", "review_comment")
        identifier = str(self._number(body, "id", "review_comment"))
        self.logger.debug("Reading the comment %s.", identifier)
        text = "" if body.get("body") is None else self._text(body, "body", "review_comment")
        line = body.get("line")
        replied = body.get("in_reply_to_id")
        posted_at = self._time(body, "created_at", "review_comment")
        updated_at = self._time(body, "updated_at", "review_comment")
        edited = updated_at != posted_at
        return ReviewComment(
            id=identifier,
            author=self._text(self._child(body, "user", "review_comment"), "login", "review_comment"),
            body=text,
            path=self._optional_text(body, "path"),
            line=line if isinstance(line, int) and not isinstance(line, bool) else None,
            thread=identifier if replied is None else str(self._number(body, "in_reply_to_id", "review_comment")),
            posted_at=posted_at,
            edited=edited,
            changed_at=updated_at if edited else None,
        )

    def protection(self, branch: str, data: JsonValue) -> BranchProtection:
        """Read the protection of a branch.

        Args:
            branch (str): The branch.
            data (JsonValue): The body of the protection call.

        Returns:
            BranchProtection: The rules, with defaults for what is missing.
        """
        self.logger.debug("Reading the protection of %s.", branch)
        body = self._object(data, "protection", "protection")
        checks = body.get("required_status_checks")
        contexts = checks.get("contexts") if isinstance(checks, dict) else None
        reviews = body.get("required_pull_request_reviews")
        count = reviews.get("required_approving_review_count") if isinstance(reviews, dict) else None
        return BranchProtection(
            branch=branch,
            required_checks=[item for item in contexts if isinstance(item, str)] if isinstance(contexts, list) else [],
            required_approvals=count if isinstance(count, int) and not isinstance(count, bool) else 0,
            force_push_allowed=self._enabled(body, "allow_force_pushes"),
            signed_commits=self._enabled(body, "required_signatures"),
            notes=[],
        )

    def workflow_run(self, data: JsonValue, workflow: str) -> WorkflowRun:
        """Read a workflow run.

        Args:
            data (JsonValue): The body of a workflow run.
            workflow (str): The workflow it belongs to.

        Returns:
            WorkflowRun: The run.
        """
        self.logger.debug("Reading run of workflow %s.", workflow)
        body = self._object(data, "workflow_run", "workflow_run")
        conclusion = body.get("conclusion")
        return WorkflowRun(
            id=str(self._number(body, "id", "workflow_run")),
            workflow=workflow,
            state=self._run_state(
                self._text(body, "status", "workflow_run"), conclusion if isinstance(conclusion, str) else None
            ),
            address=self._text(body, "html_url", "workflow_run"),
        )

    def issue(self, data: JsonValue) -> GitIssue:
        """Read an issue.

        Args:
            data (JsonValue): The body of an issue.

        Returns:
            GitIssue: The issue.
        """
        self.logger.debug("Reading an issue.")
        body = self._object(data, "issue", "issue")
        return GitIssue(number=self._number(body, "number", "issue"), address=self._text(body, "html_url", "issue"))
