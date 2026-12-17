from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.access.check.exception import (
    SEAccessCheckInvalidAccount,
    SEAccessCheckInvalidGranted,
    SEAccessCheckInvalidNeeded,
)
from hscaffold.model.extension.adapter.pm.model import PmModel
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class AccessCheck(PmModel):
    """The answer of ``check_access``.

    Attributes:
        account (Optional[ToolAccount]): The account the check found.
        granted (List[str]): The permissions the account has.
        needed (List[str]): The permissions the adapter needs.
    """

    account: Optional[ToolAccount] = Field(default=None, description="The account the check found.")
    granted: List[str] = Field(default_factory=list, description="The permissions the account has.")
    needed: List[str] = Field(default_factory=list, description="The permissions the adapter needs.")

    @field_validator("account", mode="before")
    def validate_account(cls, value: JsonValue) -> Optional[ToolAccount]:
        """Check that the account is a ``ToolAccount``, its dict, or absent.

        Args:
            value (JsonValue): The raw account.

        Returns:
            Optional[ToolAccount]: The account, or ``None``.

        Raises:
            SEAccessCheckInvalidAccount: If the value is none of these.
        """
        if value is None or isinstance(value, ToolAccount):
            return value
        if isinstance(value, dict):
            return ToolAccount.model_validate(value)
        raise SEAccessCheckInvalidAccount(
            f"Invalid account: {value!r}.",
            "Must be a ToolAccount, its mapping or None.",
        )

    @field_validator("granted", mode="before")
    def validate_granted(cls, value: JsonValue) -> List[str]:
        """Check that the granted are a list of non-empty strings.

        Args:
            value (JsonValue): The raw granted.

        Returns:
            List[str]: The stripped granted, in order.

        Raises:
            SEAccessCheckInvalidGranted: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEAccessCheckInvalidGranted(
                f"Invalid granted: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("needed", mode="before")
    def validate_needed(cls, value: JsonValue) -> List[str]:
        """Check that the needed are a list of non-empty strings.

        Args:
            value (JsonValue): The raw needed.

        Returns:
            List[str]: The stripped needed, in order.

        Raises:
            SEAccessCheckInvalidNeeded: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEAccessCheckInvalidNeeded(
                f"Invalid needed: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @property
    def missing(self) -> List[str]:
        """List the needed permissions the account does not have.

        Returns:
            List[str]: The items of ``needed`` not in ``granted``, in the order of ``needed``.
        """
        return [item for item in self.needed if item not in self.granted]
