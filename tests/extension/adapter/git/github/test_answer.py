from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.reader.reader import GitHubAnswer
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


class TestGitHubAnswer:
    PULL: ClassVar[Dict[str, JsonValue]] = {
        "number": 7,
        "html_url": "https://github.com/o/r/pull/7",
        "state": "open",
        "merged_at": None,
        "draft": False,
        "head": {"ref": "feature/x"},
        "base": {"ref": "develop"},
        "labels": [{"name": "automerge"}, {"name": "bug"}],
    }
    COMMENT: ClassVar[Dict[str, JsonValue]] = {
        "id": 101,
        "user": {"login": "ada", "type": "User"},
        "body": "Rename this.",
        "path": "src/demo.py",
        "line": 12,
        "created_at": "2026-01-02T10:00:00Z",
        "updated_at": "2026-01-02T10:00:00Z",
    }

    def _run(self, name: str, started_at: str, run_id: int, status: str, conclusion: str) -> Dict[str, JsonValue]:
        return {
            "id": run_id,
            "name": name,
            "status": status,
            "conclusion": conclusion if status == "completed" else None,
            "started_at": started_at,
            "html_url": f"https://github.com/o/r/runs/{run_id}",
        }

    def _states(self, runs: List[JsonValue]) -> Dict[str, CheckState]:
        checks = GitHubAnswer().check_runs({"check_runs": runs}, {"statuses": []})
        return {check.name: check.state for check in checks}

    def test_a_user_becomes_a_person_account(self) -> None:
        account = GitHubAnswer().account({"login": "ada", "name": "Ada L.", "type": "User"})
        assert account == GitAccount(login="ada", display_name="Ada L.", kind=GitAccountKind.PERSON)

    def test_a_bot_becomes_an_automation_account(self) -> None:
        account = GitHubAnswer().account({"login": "robot[bot]", "name": None, "type": "Bot"})
        assert account.kind == GitAccountKind.AUTOMATION

    @pytest.mark.parametrize(
        "body",
        [
            {"login": "ada", "type": "User"},
            {"login": "ada", "name": None, "type": "User"},
            {"login": "ada", "name": "", "type": "User"},
        ],
    )
    def test_a_missing_or_empty_name_gives_no_display_name(self, body: Dict[str, JsonValue]) -> None:
        assert GitHubAnswer().account(body).display_name is None

    def test_a_branch_gives_its_name_and_sha(self) -> None:
        branch = GitHubAnswer().branch({"name": "develop", "commit": {"sha": "abc123"}})
        assert branch == GitBranch(name="develop", commit="abc123")

    @pytest.mark.parametrize(
        ("state", "merged_at", "expected"),
        [
            ("open", None, PullRequestState.OPEN),
            ("closed", None, PullRequestState.CLOSED),
            ("closed", "2026-01-02T03:04:05Z", PullRequestState.MERGED),
        ],
    )
    def test_a_pull_request_state_follows_state_and_merge_date(
        self, state: str, merged_at: str, expected: PullRequestState
    ) -> None:
        body: Dict[str, JsonValue] = {**self.PULL, "state": state, "merged_at": merged_at}
        assert GitHubAnswer().pull_request(body).state == expected

    def test_a_pull_request_gives_its_fields(self) -> None:
        pull = GitHubAnswer().pull_request({**self.PULL, "draft": True})
        assert pull == PullRequest(
            number=7,
            address="https://github.com/o/r/pull/7",
            head="feature/x",
            base="develop",
            state=PullRequestState.OPEN,
            draft=True,
            labels=["automerge", "bug"],
        )

    def test_a_pull_request_keeps_the_checks_and_approvals_passed_in(self) -> None:
        checks = [CheckRun(name="ci", state=CheckState.SUCCESS)]
        approval = Approval(
            account=GitAccount(login="ada", kind=GitAccountKind.PERSON),
            approved_at=datetime(2026, 1, 1, tzinfo=UTC),
        )
        pull = GitHubAnswer().pull_request(self.PULL, checks, [approval])
        assert (pull.checks, pull.approvals) == (checks, [approval])

    def test_a_pull_request_without_checks_or_approvals_has_none(self) -> None:
        pull = GitHubAnswer().pull_request(self.PULL)
        assert (pull.checks, pull.approvals) == ([], [])

    def test_the_later_run_wins_when_it_succeeded(self) -> None:
        runs: List[JsonValue] = [
            self._run("ci", "2026-01-01T10:00:00Z", 1, "completed", "failure"),
            self._run("ci", "2026-01-01T11:00:00Z", 2, "completed", "success"),
        ]
        assert self._states(runs) == {"ci": CheckState.SUCCESS}

    def test_the_later_run_wins_when_it_failed(self) -> None:
        runs: List[JsonValue] = [
            self._run("ci", "2026-01-01T11:00:00Z", 2, "completed", "failure"),
            self._run("ci", "2026-01-01T10:00:00Z", 1, "completed", "success"),
        ]
        assert self._states(runs) == {"ci": CheckState.FAILURE}

    def test_equal_start_times_are_broken_by_the_higher_id(self) -> None:
        runs: List[JsonValue] = [
            self._run("ci", "2026-01-01T10:00:00Z", 9, "completed", "success"),
            self._run("ci", "2026-01-01T10:00:00Z", 3, "completed", "failure"),
        ]
        assert self._states(runs) == {"ci": CheckState.SUCCESS}

    def test_a_run_in_progress_is_pending(self) -> None:
        runs: List[JsonValue] = [self._run("ci", "2026-01-01T10:00:00Z", 1, "in_progress", "")]
        assert self._states(runs) == {"ci": CheckState.PENDING}

    @pytest.mark.parametrize(
        ("conclusion", "expected"),
        [
            ("success", CheckState.SUCCESS),
            ("neutral", CheckState.SUCCESS),
            ("skipped", CheckState.SUCCESS),
            ("failure", CheckState.FAILURE),
            ("cancelled", CheckState.FAILURE),
            ("timed_out", CheckState.FAILURE),
            ("action_required", CheckState.FAILURE),
        ],
    )
    def test_a_conclusion_maps_to_a_state(self, conclusion: str, expected: CheckState) -> None:
        runs: List[JsonValue] = [self._run("ci", "2026-01-01T10:00:00Z", 1, "completed", conclusion)]
        assert self._states(runs) == {"ci": expected}

    def test_a_check_run_gives_its_address_and_start_time(self) -> None:
        runs: List[JsonValue] = [self._run("ci", "2026-01-01T10:00:00Z", 5, "completed", "success")]
        check = GitHubAnswer().check_runs({"check_runs": runs}, {"statuses": []})[0]
        assert (check.address, check.run_at) == (
            "https://github.com/o/r/runs/5",
            datetime(2026, 1, 1, 10, tzinfo=UTC),
        )

    @pytest.mark.parametrize(
        ("status", "expected"),
        [
            ("success", CheckState.SUCCESS),
            ("pending", CheckState.PENDING),
            ("failure", CheckState.FAILURE),
            ("error", CheckState.FAILURE),
        ],
    )
    def test_a_status_maps_to_a_state(self, status: str, expected: CheckState) -> None:
        statuses: List[JsonValue] = [
            {"context": "lint", "state": status, "target_url": "https://x/1", "updated_at": "2026-01-01T10:00:00Z"}
        ]
        checks = GitHubAnswer().check_runs({"check_runs": []}, {"statuses": statuses})
        assert checks == [
            CheckRun(name="lint", state=expected, address="https://x/1", run_at=datetime(2026, 1, 1, 10, tzinfo=UTC))
        ]

    def test_the_latest_status_per_context_wins(self) -> None:
        statuses: List[JsonValue] = [
            {"context": "lint", "state": "success", "target_url": "https://x/1", "updated_at": "2026-01-01T10:00:00Z"},
            {"context": "lint", "state": "failure", "target_url": "https://x/2", "updated_at": "2026-01-01T12:00:00Z"},
        ]
        checks = GitHubAnswer().check_runs({"check_runs": []}, {"statuses": statuses})
        assert [(check.name, check.state) for check in checks] == [("lint", CheckState.FAILURE)]

    @pytest.mark.parametrize(
        ("run_hour", "status_hour", "expected"), [(12, 10, CheckState.SUCCESS), (10, 12, CheckState.FAILURE)]
    )
    def test_a_name_in_both_keeps_the_later_run(self, run_hour: int, status_hour: int, expected: CheckState) -> None:
        runs: List[JsonValue] = [self._run("ci", f"2026-01-01T{run_hour}:00:00Z", 1, "completed", "success")]
        statuses: List[JsonValue] = [
            {
                "context": "ci",
                "state": "failure",
                "target_url": "https://x/1",
                "updated_at": f"2026-01-01T{status_hour}:00:00Z",
            }
        ]
        checks = GitHubAnswer().check_runs({"check_runs": runs}, {"statuses": statuses})
        assert [(check.name, check.state) for check in checks] == [("ci", expected)]

    def test_checks_are_sorted_by_name(self) -> None:
        runs: List[JsonValue] = [
            self._run("zeta", "2026-01-01T10:00:00Z", 1, "completed", "success"),
            self._run("alpha", "2026-01-01T10:00:00Z", 2, "completed", "success"),
        ]
        statuses: List[JsonValue] = [
            {"context": "mid", "state": "success", "target_url": "https://x/1", "updated_at": "2026-01-01T10:00:00Z"}
        ]
        checks = GitHubAnswer().check_runs({"check_runs": runs}, {"statuses": statuses})
        assert [check.name for check in checks] == ["alpha", "mid", "zeta"]

    def _call(self, method: str, body: JsonValue) -> None:
        answer = GitHubAnswer()
        if method == "check_runs":
            answer.check_runs(body, {"statuses": []})
        elif method == "workflow_run":
            answer.workflow_run(body, "release.yml")
        else:
            getattr(answer, method)(body)

    def _review(self, login: str, state: str, submitted_at: str) -> Dict[str, JsonValue]:
        return {"user": {"login": login, "type": "User"}, "state": state, "submitted_at": submitted_at}

    def test_an_approval_gives_the_account_and_the_time(self) -> None:
        approvals = GitHubAnswer().approvals([self._review("ada", "APPROVED", "2026-01-01T10:00:00Z")])
        assert approvals == [
            Approval(
                account=GitAccount(login="ada", kind=GitAccountKind.PERSON),
                approved_at=datetime(2026, 1, 1, 10, tzinfo=UTC),
            )
        ]

    def test_a_later_change_request_cancels_an_approval(self) -> None:
        reviews: List[JsonValue] = [
            self._review("ada", "APPROVED", "2026-01-01T10:00:00Z"),
            self._review("ada", "CHANGES_REQUESTED", "2026-01-01T11:00:00Z"),
        ]
        assert GitHubAnswer().approvals(reviews) == []

    def test_a_later_approval_replaces_a_change_request(self) -> None:
        reviews: List[JsonValue] = [
            self._review("ada", "APPROVED", "2026-01-01T12:00:00Z"),
            self._review("ada", "CHANGES_REQUESTED", "2026-01-01T11:00:00Z"),
        ]
        assert [approval.account.login for approval in GitHubAnswer().approvals(reviews)] == ["ada"]

    def test_approvals_are_sorted_by_time(self) -> None:
        reviews: List[JsonValue] = [
            self._review("bob", "APPROVED", "2026-01-01T12:00:00Z"),
            self._review("ada", "APPROVED", "2026-01-01T10:00:00Z"),
        ]
        assert [approval.account.login for approval in GitHubAnswer().approvals(reviews)] == ["ada", "bob"]

    def test_a_full_protection_gives_its_fields(self) -> None:
        data: Dict[str, JsonValue] = {
            "required_status_checks": {"strict": True, "contexts": ["ci", "lint"]},
            "required_pull_request_reviews": {"required_approving_review_count": 2},
            "allow_force_pushes": {"enabled": True},
            "required_signatures": {"enabled": True},
        }
        assert GitHubAnswer().protection("develop", data) == BranchProtection(
            branch="develop",
            required_checks=["ci", "lint"],
            required_approvals=2,
            force_push_allowed=True,
            signed_commits=True,
            notes=[],
        )

    def test_an_empty_protection_gives_the_defaults(self) -> None:
        assert GitHubAnswer().protection("develop", {}) == BranchProtection(
            branch="develop",
            required_checks=[],
            required_approvals=0,
            force_push_allowed=False,
            signed_commits=False,
            notes=[],
        )

    @pytest.mark.parametrize(
        ("status", "conclusion", "expected"),
        [
            ("completed", "success", CheckState.SUCCESS),
            ("completed", "failure", CheckState.FAILURE),
            ("in_progress", None, CheckState.PENDING),
            ("queued", None, CheckState.PENDING),
        ],
    )
    def test_a_workflow_run_gives_its_id_as_a_string_and_its_state(
        self, status: str, conclusion: str, expected: CheckState
    ) -> None:
        body: Dict[str, JsonValue] = {
            "id": 1234,
            "status": status,
            "conclusion": conclusion,
            "html_url": "https://github.com/o/r/actions/runs/1234",
        }
        assert GitHubAnswer().workflow_run(body, "release.yml") == WorkflowRun(
            id="1234", workflow="release.yml", state=expected, address="https://github.com/o/r/actions/runs/1234"
        )

    def test_an_issue_gives_its_number_and_address(self) -> None:
        issue = GitHubAnswer().issue({"number": 12, "html_url": "https://github.com/o/r/issues/12"})
        assert issue == GitIssue(number=12, address="https://github.com/o/r/issues/12")

    @pytest.mark.parametrize(
        ("method", "body"),
        [
            ("account", {"type": "User"}),
            ("branch", {"name": "develop"}),
            ("issue", {"number": 3}),
            ("pull_request", {"number": 1}),
            ("check_runs", {"statuses": []}),
            ("approvals", [{"state": "APPROVED"}]),
            ("workflow_run", {"status": "completed"}),
        ],
    )
    def test_a_body_missing_a_key_is_refused(self, method: str, body: JsonValue) -> None:
        with pytest.raises(SEGitHostRefusedError) as raised:
            self._call(method, body)
        assert raised.value.adapter_id == "github"

    def test_a_pull_request_gives_the_sha_of_its_head_as_its_head_commit(self) -> None:
        body: Dict[str, JsonValue] = {**self.PULL, "head": {"ref": "feature/x", "sha": "abc123"}}
        assert GitHubAnswer().pull_request(body).head_commit == "abc123"

    def test_a_pull_request_with_no_head_sha_has_no_head_commit(self) -> None:
        assert GitHubAnswer().pull_request(self.PULL).head_commit is None

    @pytest.mark.parametrize(
        ("extra", "expected"),
        [({"mergeable": True}, True), ({"mergeable": False}, False), ({"mergeable": None}, None), ({}, None)],
    )
    def test_a_pull_request_is_mergeable_only_as_far_as_the_body_says(
        self, extra: Dict[str, JsonValue], expected: Optional[bool]
    ) -> None:
        assert GitHubAnswer().pull_request({**self.PULL, **extra}).mergeable is expected

    def test_a_pull_request_has_no_review_state_unless_one_is_passed_in(self) -> None:
        assert GitHubAnswer().pull_request(self.PULL).review_state == ReviewState.NONE

    def test_a_pull_request_keeps_the_review_state_passed_in(self) -> None:
        pull = GitHubAnswer().pull_request(self.PULL, review_state=ReviewState.APPROVED)
        assert pull.review_state == ReviewState.APPROVED

    @pytest.mark.parametrize(
        ("reviews", "expected"),
        [
            ([], ReviewState.NONE),
            ([("ada", "APPROVED")], ReviewState.APPROVED),
            ([("ada", "CHANGES_REQUESTED")], ReviewState.CHANGES_REQUESTED),
            ([("ada", "APPROVED"), ("bob", "CHANGES_REQUESTED")], ReviewState.CHANGES_REQUESTED),
            ([("ada", "CHANGES_REQUESTED"), ("ada", "APPROVED")], ReviewState.APPROVED),
            ([("ada", "APPROVED"), ("ada", "CHANGES_REQUESTED")], ReviewState.CHANGES_REQUESTED),
            ([("ada", "APPROVED"), ("ada", "COMMENTED")], ReviewState.APPROVED),
            ([("ada", "CHANGES_REQUESTED"), ("ada", "PENDING")], ReviewState.CHANGES_REQUESTED),
            ([("ada", "CHANGES_REQUESTED"), ("ada", "DISMISSED")], ReviewState.NONE),
            ([("ada", "APPROVED"), ("ada", "DISMISSED")], ReviewState.NONE),
            ([("ada", "COMMENTED"), ("bob", "PENDING")], ReviewState.NONE),
        ],
    )
    def test_the_review_state_follows_the_latest_verdict_of_each_reviewer(
        self, reviews: List[Tuple[str, str]], expected: ReviewState
    ) -> None:
        body: List[JsonValue] = [
            self._review(login, state, f"2026-01-01T{10 + index}:00:00Z")
            for index, (login, state) in enumerate(reviews)
        ]
        assert GitHubAnswer().review_state(body) == expected

    def test_an_inline_comment_gives_its_fields(self) -> None:
        assert GitHubAnswer().review_comment(self.COMMENT) == ReviewComment(
            id="101",
            author="ada",
            body="Rename this.",
            path="src/demo.py",
            line=12,
            thread="101",
            posted_at=datetime(2026, 1, 2, 10, tzinfo=UTC),
        )

    def test_a_reply_takes_the_thread_of_the_comment_it_answers(self) -> None:
        comment = GitHubAnswer().review_comment({**self.COMMENT, "id": 102, "in_reply_to_id": 101})
        assert (comment.id, comment.thread) == ("102", "101")

    def test_an_edited_comment_gives_the_time_it_changed(self) -> None:
        comment = GitHubAnswer().review_comment({**self.COMMENT, "updated_at": "2026-01-02T13:00:00Z"})
        assert (comment.edited, comment.changed_at) == (True, datetime(2026, 1, 2, 13, tzinfo=UTC))

    def test_an_outdated_comment_has_no_line(self) -> None:
        comment = GitHubAnswer().review_comment({**self.COMMENT, "line": None, "original_line": 4})
        assert (comment.path, comment.line) == ("src/demo.py", None)

    def test_a_conversation_comment_has_no_path_and_no_line(self) -> None:
        body = {key: value for key, value in self.COMMENT.items() if key not in ("path", "line")}
        comment = GitHubAnswer().review_comment(body)
        assert (comment.path, comment.line, comment.thread) == (None, None, "101")

    def test_a_comment_with_a_null_body_has_an_empty_one(self) -> None:
        assert GitHubAnswer().review_comment({**self.COMMENT, "body": None}).body == ""

    @pytest.mark.parametrize("body", [None, "comment", [], 3])
    def test_a_comment_that_is_not_an_object_is_refused(self, body: JsonValue) -> None:
        with pytest.raises(SEGitHostRefusedError) as raised:
            GitHubAnswer().review_comment(body)
        assert raised.value.adapter_id == "github"
