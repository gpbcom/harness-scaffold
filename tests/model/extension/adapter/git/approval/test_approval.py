from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, List, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.approval.exception import (
    SEApprovalInvalidAccount,
    SEApprovalInvalidApprovedAt,
)

APPROVED_AT = datetime(2026, 5, 4, 12, 30, tzinfo=UTC)


class TestApproval:
    def test_defaults(self) -> None:
        with pytest.raises((SEApprovalInvalidAccount, ValidationError)):
            Approval.model_validate({})
        with pytest.raises((SEApprovalInvalidApprovedAt, ValidationError)):
            Approval.model_validate({"account": {"login": "octocat"}})

    def test_full_valid_construction(self) -> None:
        account = GitAccount(login="octocat")
        approval = Approval(account=account, approved_at=APPROVED_AT)
        assert approval.account == account
        assert approval.approved_at == APPROVED_AT

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEApprovalInvalidAccount):
            Approval.model_validate({"account": None, "approved_at": APPROVED_AT})
        with pytest.raises(SEApprovalInvalidApprovedAt):
            Approval.model_validate({"account": GitAccount(login="octocat"), "approved_at": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("account", "octocat", SEApprovalInvalidAccount),
            ("account", 5, SEApprovalInvalidAccount),
            ("approved_at", "yesterday", SEApprovalInvalidApprovedAt),
            ("approved_at", "", SEApprovalInvalidApprovedAt),
            ("approved_at", 5, SEApprovalInvalidApprovedAt),
            ("approved_at", ["2026-05-04"], SEApprovalInvalidApprovedAt),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: Union[str, int, List[str]], exception: type) -> None:
        with pytest.raises(exception):
            Approval.model_validate({"account": {"login": "octocat"}, "approved_at": APPROVED_AT, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            Approval.model_validate({"account": {"login": "octocat"}, "approved_at": APPROVED_AT, "colour": "red"})

    def test_round_trip(self) -> None:
        approval = Approval(account=GitAccount(login="octocat"), approved_at=APPROVED_AT)
        dumped = approval.model_dump(mode="json")
        assert Approval.model_validate(dumped) == approval

    @pytest.mark.parametrize("as_dict", [False, True])
    def test_the_account_is_accepted_as_an_instance_or_as_a_dict(self, as_dict: bool) -> None:
        account: Union[GitAccount, Dict[str, str]] = {"login": "octocat"} if as_dict else GitAccount(login="octocat")
        approval = Approval.model_validate({"account": account, "approved_at": APPROVED_AT})
        assert approval.account == GitAccount(login="octocat")

    def test_approved_at_takes_an_iso_8601_string(self) -> None:
        data = {"account": {"login": "octocat"}, "approved_at": "2026-05-04T12:30:00+00:00"}
        assert Approval.model_validate(data).approved_at == APPROVED_AT
