from __future__ import annotations

# Standard library imports
from datetime import datetime

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.exception import (
    SEApprovalInvalidAccount,
    SEApprovalInvalidApprovedAt,
)


class Approval(BaseModel):
    """An approval of a pull request and who gave it.

    Attributes:
        account (GitAccount): The account that approved.
        approved_at (datetime): When the approval was given.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    account: GitAccount = Field(description="The account that approved.")
    approved_at: datetime = Field(description="When the approval was given.")

    @field_validator("account", mode="before")
    def validate_account(cls, value: JsonValue) -> GitAccount:
        """Check that the account is a ``GitAccount`` or a dict that makes one.

        Args:
            value (JsonValue): The raw account.

        Returns:
            GitAccount: The account.

        Raises:
            SEApprovalInvalidAccount: If the value is neither.
        """
        if isinstance(value, GitAccount):
            return value
        if isinstance(value, dict):
            return GitAccount.model_validate(value)
        raise SEApprovalInvalidAccount(
            f"Invalid account: {value!r}.",
            "Must be a GitAccount or a dict that makes one.",
        )

    @field_validator("approved_at", mode="before")
    def validate_approved_at(cls, value: JsonValue) -> datetime:
        """Check that the approval date is a ``datetime`` or an ISO 8601 string.

        Args:
            value (JsonValue): The raw approval date.

        Returns:
            datetime: The approval date.

        Raises:
            SEApprovalInvalidApprovedAt: If the value is neither.
        """
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError as error:
                raise SEApprovalInvalidApprovedAt(
                    f"Invalid approved_at: {value!r}.",
                    "Must be a datetime or an ISO 8601 string.",
                ) from error
        raise SEApprovalInvalidApprovedAt(
            f"Invalid approved_at: {value!r}.",
            "Must be a datetime or an ISO 8601 string.",
        )
