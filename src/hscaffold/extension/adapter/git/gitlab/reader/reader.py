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
from hscaffold.model.extension.adapter.git.enums import CheckState, GitAccountKind, PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class GitLabReader:
    """Translate the answers of the GitLab REST API v4 into the engine's models, with no call made.

    Attributes:
        SUCCESS_STATUSES (ClassVar[Tuple[str, ...]]): The job statuses that count as a success.
        FAILURE_STATUSES (ClassVar[Tuple[str, ...]]): The job statuses that count as a failure.
        TIME_KEYS (ClassVar[Tuple[str, ...]]): The job keys that give the run time, the first set one winning.
        STATES (ClassVar[Dict[str, PullRequestState]]): The engine state of each GitLab state.
        QUERIES (ClassVar[Dict[PullRequestState, str]]): The GitLab ``state`` query value of each engine state.
        DRAFT_PREFIX (ClassVar[str]): The title prefix of a draft merge request.
        APPROVED_NOTE (ClassVar[str]): The body of the system note of an approval.
        UNAPPROVED_NOTE (ClassVar[str]): The body of the system note of a withdrawn approval.
        NOTE_UNPROTECTED (ClassVar[str]): The note for a branch that is not protected.
        NOTE_CHECKS_REQUIRED (ClassVar[str]): The note for required checks when a pipeline must succeed.
        NOTE_CHECKS_OPTIONAL (ClassVar[str]): The note for required checks when no pipeline is required.
        NOTE_NO_RULES (ClassVar[str]): The note when GitLab gave no approval rules.
        NOTE_NO_PUSH_RULE (ClassVar[str]): The note when GitLab gave no push rule.
        MERGEABLE_STATUS (ClassVar[str]): The detailed merge status of a mergeable merge request.
        PENDING_STATUSES (ClassVar[Tuple[str, ...]]): The detailed merge statuses GitLab has not yet decided.
        logger (Logger): Logger of the class.

    Notes:
        - **No token key of the answer is ever copied.**
        - It reads users into accounts, merge requests and their notes into pull requests, approvals and review
          comments, the jobs and the status of a pipeline into checks and a run, and the rules of a branch into its
          protection.
    """

    SUCCESS_STATUSES: ClassVar[Tuple[str, ...]] = ("success",)
    FAILURE_STATUSES: ClassVar[Tuple[str, ...]] = ("failed", "canceled")
    TIME_KEYS: ClassVar[Tuple[str, ...]] = ("finished_at", "started_at", "created_at")
    STATES: ClassVar[Dict[str, PullRequestState]] = {
        "opened": PullRequestState.OPEN,
        "merged": PullRequestState.MERGED,
        "closed": PullRequestState.CLOSED,
        "locked": PullRequestState.CLOSED,
    }
    QUERIES: ClassVar[Dict[PullRequestState, str]] = {
        PullRequestState.OPEN: "opened",
        PullRequestState.MERGED: "merged",
        PullRequestState.CLOSED: "closed",
    }
    DRAFT_PREFIX: ClassVar[str] = "Draft: "
    APPROVED_NOTE: ClassVar[str] = "approved this merge request"
    UNAPPROVED_NOTE: ClassVar[str] = "unapproved this merge request"
    NOTE_UNPROTECTED: ClassVar[str] = "branch: {branch} is not protected on GitLab."
    NOTE_CHECKS_REQUIRED: ClassVar[str] = (
        "required_checks: GitLab names no required checks; the whole pipeline must succeed to merge."
    )
    NOTE_CHECKS_OPTIONAL: ClassVar[str] = (
        "required_checks: GitLab names no required checks, and no pipeline is required to merge."
    )
    NOTE_NO_RULES: ClassVar[str] = "required_approvals: GitLab gave no approval rules for this project."
    NOTE_NO_PUSH_RULE: ClassVar[str] = "signed_commits: GitLab gave no push rule for this project."
    MERGEABLE_STATUS: ClassVar[str] = "mergeable"
    PENDING_STATUSES: ClassVar[Tuple[str, ...]] = ("checking", "unchecked", "preparing")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger, one of the class when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _run_at(self, job: Dict[str, JsonValue]) -> Optional[datetime]:
        """Read the time of a job's run.

        Args:
            job (Dict[str, JsonValue]): The job.

        Returns:
            Optional[datetime]: The first set of the time keys, parsed, or ``None``.
        """
        for key in self.TIME_KEYS:
            value = job.get(key)
            if isinstance(value, str) and value:
                self.logger.debug("Read the run time of job %s from %s.", job.get("name"), key)
                return datetime.fromisoformat(value)
        self.logger.debug("Job %s has no run time.", job.get("name"))
        return None

    def _address(self, body: Dict[str, JsonValue]) -> Optional[str]:
        """Read the web address of a job or a pipeline.

        Args:
            body (Dict[str, JsonValue]): The job or the pipeline.

        Returns:
            Optional[str]: The address, or ``None``.
        """
        value = body.get("web_url")
        self.logger.debug("Read the address %s.", value)
        return value if isinstance(value, str) else None

    def _time_of(self, entry: Tuple[datetime, Dict[str, JsonValue]]) -> datetime:
        """Give the time of a dated note, to sort by.

        Args:
            entry (Tuple[datetime, Dict[str, JsonValue]]): The time and the note.

        Returns:
            datetime: The time.
        """
        return entry[0]

    def _approved_time_of(self, approval: Approval) -> datetime:
        """Give the time of an approval, to sort by.

        Args:
            approval (Approval): The approval.

        Returns:
            datetime: When it was given.
        """
        return approval.approved_at

    def _dated_system_notes(self, notes: List[JsonValue]) -> List[Tuple[datetime, Dict[str, JsonValue]]]:
        """Keep the system notes and date them, in ascending time.

        Args:
            notes (List[JsonValue]): The notes, as the API answers them.

        Returns:
            List[Tuple[datetime, Dict[str, JsonValue]]]: The system notes with their time, oldest first.
        """
        dated: List[Tuple[datetime, Dict[str, JsonValue]]] = []
        for note in notes:
            if not isinstance(note, dict) or note.get("system") is not True:
                self.logger.debug("Skipped a note that is not a system note.")
                continue
            created_at = note.get("created_at")
            if not isinstance(created_at, str):
                self.logger.warning("Skipped a system note with no creation time.")
                continue
            dated.append((datetime.fromisoformat(created_at), note))
        return sorted(dated, key=self._time_of)

    def _applies(self, rule: Dict[str, JsonValue], branch: str) -> bool:
        """Tell whether an approval rule applies to a branch.

        Args:
            rule (Dict[str, JsonValue]): The approval rule.
            branch (str): The branch.

        Returns:
            bool: ``True`` when the rule names no branch or names this one.
        """
        branches = rule.get("protected_branches")
        if not isinstance(branches, list) or not branches:
            self.logger.debug("A rule for every branch applies to %s.", branch)
            return True
        return any(isinstance(entry, dict) and entry.get("name") == branch for entry in branches)

    def _required_approvals(self, branch: str, rules: List[JsonValue]) -> int:
        """Count the approvals required on a branch.

        Args:
            branch (str): The branch.
            rules (List[JsonValue]): The approval rules of the project.

        Returns:
            int: The highest ``approvals_required`` of the rules that apply, ``0`` when none does.
        """
        counts = [0]
        for rule in rules:
            required = rule.get("approvals_required") if isinstance(rule, dict) else None
            if isinstance(rule, dict) and isinstance(required, int) and self._applies(rule, branch):
                counts.append(required)
        self.logger.debug("Branch %s needs %d approvals.", branch, max(counts))
        return max(counts)

    def _mergeable(self, status: JsonValue) -> Optional[bool]:
        """Tell whether a detailed merge status lets the merge request merge.

        Args:
            status (JsonValue): The ``detailed_merge_status`` of the merge request.

        Returns:
            Optional[bool]: ``None`` while GitLab has not decided or gives no status.
        """
        if status is None or status in self.PENDING_STATUSES:
            self.logger.debug("GitLab has not said whether the merge request is mergeable.")
            return None
        return status == self.MERGEABLE_STATUS

    ############################
    # Publicly Exposed Methods #
    ############################

    def to_account(self, user: Dict[str, JsonValue]) -> GitAccount:
        """Translate one GitLab user into an account.

        Args:
            user (Dict[str, JsonValue]): The user, as the API answers it.

        Returns:
            GitAccount: The account, an automation for a bot and a person otherwise.
        """
        name = user.get("name")
        display_name = name if isinstance(name, str) and name.strip() else None
        kind = GitAccountKind.AUTOMATION if user.get("bot") is True else GitAccountKind.PERSON
        self.logger.debug("Read a GitLab user of kind %s.", kind.value)
        fields: Dict[str, JsonValue] = {"login": user["username"], "display_name": display_name, "kind": kind.value}
        return GitAccount.model_validate(fields)

    def to_check_state(self, status: str) -> CheckState:
        """Turn a GitLab status into a check state.

        Args:
            status (str): The GitLab job or pipeline status.

        Returns:
            CheckState: The state, ``PENDING`` for any status that is neither a success nor a failure.
        """
        if status in self.SUCCESS_STATUSES:
            return CheckState.SUCCESS
        if status in self.FAILURE_STATUSES:
            return CheckState.FAILURE
        self.logger.debug("Status %s counts as pending.", status)
        return CheckState.PENDING

    def to_checks(self, jobs: List[JsonValue]) -> List[CheckRun]:
        """Turn the jobs of one pipeline into checks, each judged by its latest run.

        Args:
            jobs (List[JsonValue]): The jobs of the pipeline.

        Returns:
            List[CheckRun]: One check per job name, sorted by name.
        """
        latest: Dict[str, Dict[str, JsonValue]] = {}
        for job in jobs:
            if not isinstance(job, dict):
                continue
            name = str(job["name"])
            kept = latest.get(name)
            job_id = job.get("id")
            kept_id = kept.get("id") if kept is not None else None
            if kept is None or not isinstance(kept_id, int) or (isinstance(job_id, int) and job_id > kept_id):
                latest[name] = job
        checks = [
            CheckRun(
                name=name,
                state=self.to_check_state(str(job["status"])),
                address=self._address(job),
                run_at=self._run_at(job),
            )
            for name, job in latest.items()
        ]
        self.logger.info("Read %d checks from %d jobs.", len(checks), len(jobs))
        return sorted(checks, key=lambda check: check.name)

    def to_run(self, pipeline: Dict[str, JsonValue], workflow: str) -> WorkflowRun:
        """Turn a pipeline into a workflow run.

        Args:
            pipeline (Dict[str, JsonValue]): The pipeline.
            workflow (str): The workflow the pipeline belongs to.

        Returns:
            WorkflowRun: The run.
        """
        run = WorkflowRun(
            id=str(pipeline["id"]),
            workflow=workflow,
            state=self.to_check_state(str(pipeline["status"])),
            address=self._address(pipeline),
        )
        self.logger.info("Read pipeline %s as a run of %s.", run.id, workflow)
        return run

    def to_state(self, value: str) -> PullRequestState:
        """Translate a GitLab merge request state.

        Args:
            value (str): The GitLab state.

        Returns:
            PullRequestState: The engine state, ``CLOSED`` for an unknown value.
        """
        state = self.STATES.get(value)
        if state is None:
            self.logger.warning("Unknown GitLab merge request state %r, taken as closed.", value)
            return PullRequestState.CLOSED
        self.logger.debug("GitLab state %s is %s.", value, state.value)
        return state

    def state_query(self, state: PullRequestState) -> str:
        """Give the GitLab ``state`` query value of an engine state.

        Args:
            state (PullRequestState): The engine state.

        Returns:
            str: The query value.
        """
        return self.QUERIES[state]

    def to_pull_request(
        self, data: Dict[str, JsonValue], checks: List[CheckRun], approvals: List[Approval]
    ) -> PullRequest:
        """Translate one merge request into a pull request.

        Args:
            data (Dict[str, JsonValue]): The merge request, as the API answers it.
            checks (List[CheckRun]): The checks of the merge request.
            approvals (List[Approval]): The approvals of the merge request.

        Returns:
            PullRequest: The pull request, numbered by the project-scoped ``iid``.
        """
        state_value = data["state"]
        state = self.to_state(state_value if isinstance(state_value, str) else "")
        draft = data.get("draft") is True or data.get("work_in_progress") is True
        raw_labels = data.get("labels")
        labels = [label for label in raw_labels if isinstance(label, str)] if isinstance(raw_labels, list) else []
        self.logger.debug("Read merge request %s as a draft: %s.", data["iid"], draft)
        sha = data.get("sha")
        review_state = ReviewState.APPROVED if approvals else ReviewState.NONE
        fields: Dict[str, JsonValue] = {
            "number": data["iid"],
            "address": data["web_url"],
            "head": data["source_branch"],
            "base": data["target_branch"],
            "state": state.value,
            "draft": draft,
            "labels": list(labels),
            "checks": [],
            "approvals": [],
            "head_commit": sha if isinstance(sha, str) and sha else None,
            "mergeable": self._mergeable(data.get("detailed_merge_status")),
            "review_state": review_state.value,
        }
        return PullRequest.model_validate(fields).model_copy(update={"checks": checks, "approvals": approvals})

    def to_review_comment(self, discussion: str, note: Dict[str, JsonValue]) -> ReviewComment:
        """Translate one note of a discussion into a review comment.

        Args:
            discussion (str): The id of the discussion, which is the thread of the comment.
            note (Dict[str, JsonValue]): The note, as the API answers it.

        Returns:
            ReviewComment: The comment, on a file and a line when the note has a position.
        """
        author = note["author"]
        position = note.get("position")
        placed = position if isinstance(position, dict) else {}
        line = placed.get("new_line")
        edited = note.get("updated_at") != note.get("created_at")
        self.logger.debug("Read the note %s of the discussion %s.", note["id"], discussion)
        fields: Dict[str, JsonValue] = {
            "id": str(note["id"]),
            "author": author["username"] if isinstance(author, dict) else None,
            "body": note["body"],
            "path": placed.get("new_path"),
            "line": line if isinstance(line, int) else None,
            "thread": discussion,
            "posted_at": note["created_at"],
            "edited": edited,
            "changed_at": note["updated_at"] if edited else None,
        }
        return ReviewComment.model_validate(fields)

    def to_approvals(self, notes: List[JsonValue]) -> List[Approval]:
        """Replay the system notes of a merge request into the approvals still standing.

        Args:
            notes (List[JsonValue]): The notes, as the API answers them.

        Returns:
            List[Approval]: One approval per author still approving, oldest first.
        """
        standing: Dict[str, Approval] = {}
        for created_at, note in self._dated_system_notes(notes):
            author = note.get("author")
            if not isinstance(author, dict):
                self.logger.debug("Skipped a note with no author.")
                continue
            account: GitAccount = self.to_account(author)
            body = note.get("body")
            if body == self.APPROVED_NOTE:
                standing[account.login] = Approval(account=account, approved_at=created_at)
            elif body == self.UNAPPROVED_NOTE:
                standing.pop(account.login, None)
        self.logger.debug("Replayed the notes into %d approvals.", len(standing))
        return sorted(standing.values(), key=self._approved_time_of)

    def to_protection(
        self,
        branch: str,
        protected: Optional[Dict[str, JsonValue]],
        project: Dict[str, JsonValue],
        approval_rules: Optional[List[JsonValue]],
        push_rule: Optional[Dict[str, JsonValue]],
    ) -> BranchProtection:
        """Turn GitLab's answers into the protection of one branch.

        Args:
            branch (str): The branch.
            protected (Optional[Dict[str, JsonValue]]): The protected branch, ``None`` when unprotected.
            project (Dict[str, JsonValue]): The project.
            approval_rules (Optional[List[JsonValue]]): The approval rules, ``None`` when GitLab gave none.
            push_rule (Optional[Dict[str, JsonValue]]): The push rule, ``None`` when GitLab gave none.

        Returns:
            BranchProtection: The protection, with a note for each field GitLab lacks.
        """
        notes: List[str] = []
        if protected is None:
            force_push_allowed = True
            notes.append(self.NOTE_UNPROTECTED.format(branch=branch))
        else:
            force_push_allowed = protected.get("allow_force_push") is True
        if project.get("only_allow_merge_if_pipeline_succeeds") is True:
            notes.append(self.NOTE_CHECKS_REQUIRED)
        else:
            notes.append(self.NOTE_CHECKS_OPTIONAL)
        if approval_rules is None:
            required_approvals = 0
            notes.append(self.NOTE_NO_RULES)
        else:
            required_approvals = self._required_approvals(branch, approval_rules)
        if push_rule is None:
            signed_commits = False
            notes.append(self.NOTE_NO_PUSH_RULE)
        else:
            signed_commits = push_rule.get("reject_unsigned_commits") is True
        for note in notes:
            self.logger.warning("%s", note)
        return BranchProtection(
            branch=branch,
            required_checks=[],
            required_approvals=required_approvals,
            force_push_allowed=force_push_allowed,
            signed_commits=signed_commits,
            notes=notes,
        )
