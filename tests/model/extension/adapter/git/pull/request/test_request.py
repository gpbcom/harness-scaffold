from __future__ import annotations

from datetime import UTC, datetime
from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.enums import CheckState, PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.pull.request.exception import (
    SEPullRequestInvalidAddress,
    SEPullRequestInvalidApprovals,
    SEPullRequestInvalidBase,
    SEPullRequestInvalidChecks,
    SEPullRequestInvalidDraft,
    SEPullRequestInvalidHead,
    SEPullRequestInvalidHeadCommit,
    SEPullRequestInvalidLabels,
    SEPullRequestInvalidMergeable,
    SEPullRequestInvalidNumber,
    SEPullRequestInvalidReviewState,
    SEPullRequestInvalidState,
)
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun


class TestPullRequest:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {
            "number": 7,
            "address": "https://example.test/acme/repo/pull/7",
            "head": "feature/x",
            "base": "develop",
        }

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        pull_request = PullRequest.model_validate(values)
        assert pull_request.state == PullRequestState.OPEN
        assert pull_request.draft is False
        assert pull_request.labels == []
        assert pull_request.checks == []
        assert pull_request.approvals == []
        assert pull_request.head_commit is None
        assert pull_request.review_state == ReviewState.NONE
        assert pull_request.mergeable is None

    def test_the_minimum_number_is_one(self) -> None:
        assert PullRequest.NUMBER_MIN == 1

    def test_full_valid_construction(self) -> None:
        approved_at = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
        approval = Approval(account=GitAccount(login="ann"), approved_at=approved_at)
        pull_request = PullRequest.model_validate(
            {
                "number": 12,
                "address": " https://example.test/acme/repo/pull/12 ",
                "head": " feature/x ",
                "base": " develop ",
                "state": "merged",
                "draft": True,
                "labels": [" automerge ", "bug"],
                "checks": [CheckRun(name="ci", state=CheckState.SUCCESS), {"name": "lint", "state": "failure"}],
                "approvals": [approval, {"account": {"login": "bob"}, "approved_at": approved_at.isoformat()}],
                "head_commit": " 0a1b2c3 ",
                "review_state": "changes-requested",
                "mergeable": False,
            }
        )
        assert pull_request.number == 12
        assert pull_request.address == "https://example.test/acme/repo/pull/12"
        assert pull_request.head == "feature/x"
        assert pull_request.base == "develop"
        assert pull_request.state == PullRequestState.MERGED
        assert pull_request.draft is True
        assert pull_request.labels == ["automerge", "bug"]
        assert [check.name for check in pull_request.checks] == ["ci", "lint"]
        assert pull_request.checks[1].state == CheckState.FAILURE
        assert all(isinstance(check, CheckRun) for check in pull_request.checks)
        assert [item.account.login for item in pull_request.approvals] == ["ann", "bob"]
        assert all(isinstance(item, Approval) for item in pull_request.approvals)
        assert pull_request.head_commit == "0a1b2c3"
        assert pull_request.review_state == ReviewState.CHANGES_REQUESTED
        assert pull_request.mergeable is False

    @pytest.mark.parametrize("review_state", [ReviewState.APPROVED, "approved"])
    def test_a_review_state_is_a_member_or_its_value(self, values: Dict[str, JsonValue], review_state: str) -> None:
        values["review_state"] = review_state
        pull_request = PullRequest.model_validate(values)
        assert pull_request.review_state is ReviewState.APPROVED

    @pytest.mark.parametrize(
        ("field", "default"),
        [
            ("state", PullRequestState.OPEN),
            ("draft", False),
            ("labels", []),
            ("checks", []),
            ("approvals", []),
            ("head_commit", None),
            ("review_state", ReviewState.NONE),
            ("mergeable", None),
        ],
    )
    def test_none_becomes_the_default(self, values: Dict[str, JsonValue], field: str, default: JsonValue) -> None:
        values[field] = None
        pull_request = PullRequest.model_validate(values)
        assert getattr(pull_request, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("number", None, SEPullRequestInvalidNumber),
            ("number", True, SEPullRequestInvalidNumber),
            ("number", 0, SEPullRequestInvalidNumber),
            ("number", -1, SEPullRequestInvalidNumber),
            ("number", "7", SEPullRequestInvalidNumber),
            ("address", None, SEPullRequestInvalidAddress),
            ("address", "", SEPullRequestInvalidAddress),
            ("address", "   ", SEPullRequestInvalidAddress),
            ("address", 3, SEPullRequestInvalidAddress),
            ("head", None, SEPullRequestInvalidHead),
            ("head", "", SEPullRequestInvalidHead),
            ("head", 3, SEPullRequestInvalidHead),
            ("base", None, SEPullRequestInvalidBase),
            ("base", "  ", SEPullRequestInvalidBase),
            ("base", 3, SEPullRequestInvalidBase),
            ("state", "reopened", SEPullRequestInvalidState),
            ("state", 3, SEPullRequestInvalidState),
            ("draft", "yes", SEPullRequestInvalidDraft),
            ("draft", 1, SEPullRequestInvalidDraft),
            ("labels", "bug", SEPullRequestInvalidLabels),
            ("labels", [""], SEPullRequestInvalidLabels),
            ("labels", ["  "], SEPullRequestInvalidLabels),
            ("labels", [3], SEPullRequestInvalidLabels),
            ("checks", "ci", SEPullRequestInvalidChecks),
            ("checks", [3], SEPullRequestInvalidChecks),
            ("checks", ["ci"], SEPullRequestInvalidChecks),
            ("approvals", "ann", SEPullRequestInvalidApprovals),
            ("approvals", [3], SEPullRequestInvalidApprovals),
            ("approvals", ["ann"], SEPullRequestInvalidApprovals),
            ("head_commit", "", SEPullRequestInvalidHeadCommit),
            ("head_commit", "   ", SEPullRequestInvalidHeadCommit),
            ("head_commit", 3, SEPullRequestInvalidHeadCommit),
            ("review_state", "dismissed", SEPullRequestInvalidReviewState),
            ("review_state", 3, SEPullRequestInvalidReviewState),
            ("mergeable", "yes", SEPullRequestInvalidMergeable),
            ("mergeable", 1, SEPullRequestInvalidMergeable),
            ("mergeable", 0, SEPullRequestInvalidMergeable),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PullRequest.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PullRequest.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        values.update(
            {
                "state": "closed",
                "draft": True,
                "labels": ["bug"],
                "checks": [{"name": "ci", "state": "success"}],
                "approvals": [{"account": {"login": "ann"}, "approved_at": "2026-01-02T03:04:05+00:00"}],
                "head_commit": "0a1b2c3",
                "review_state": "approved",
                "mergeable": True,
            }
        )
        pull_request = PullRequest.model_validate(values)
        dumped = pull_request.model_dump(mode="json")
        assert PullRequest.model_validate(dumped) == pull_request

    def test_a_missing_number_is_refused(self, values: Dict[str, JsonValue]) -> None:
        del values["number"]
        with pytest.raises(ValidationError):
            PullRequest.model_validate(values)

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        pull_request = PullRequest.model_validate(values)
        with pytest.raises(ValidationError):
            pull_request.draft = True
