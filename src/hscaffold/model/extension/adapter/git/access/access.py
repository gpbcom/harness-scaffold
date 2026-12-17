from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.access.exception import (
    SEGitAccessInvalidAccount,
    SEGitAccessInvalidNeededScopes,
    SEGitAccessInvalidScopes,
)
from hscaffold.model.extension.adapter.git.account.account import GitAccount


class GitAccess(BaseModel):
    """The answer of ``check_access``: the account and its scopes against the needed ones.

    Attributes:
        account (GitAccount): The account behind the credential.
        scopes (List[str]): The scopes the credential holds.
        needed_scopes (List[str]): The scopes the engine needs.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    account: GitAccount = Field(description="The account behind the credential.")
    scopes: List[str] = Field(default_factory=list, description="The scopes the credential holds.")
    needed_scopes: List[str] = Field(default_factory=list, description="The scopes the engine needs.")

    @field_validator("account", mode="before")
    def validate_account(cls, value: JsonValue) -> GitAccount:
        """Check that the account is a ``GitAccount`` or a dict that makes one.

        Args:
            value (JsonValue): The raw account.

        Returns:
            GitAccount: The account.

        Raises:
            SEGitAccessInvalidAccount: If the value is neither.
        """
        if isinstance(value, GitAccount):
            return value
        if isinstance(value, dict):
            return GitAccount.model_validate(value)
        raise SEGitAccessInvalidAccount(
            f"Invalid account: {value!r}.",
            "Must be a GitAccount or a dict that makes one.",
        )

    @field_validator("scopes", mode="before")
    def validate_scopes(cls, value: JsonValue) -> List[str]:
        """Check that the scopes are a list of non-empty strings.

        Args:
            value (JsonValue): The raw scopes.

        Returns:
            List[str]: The stripped scopes, empty for ``None``.

        Raises:
            SEGitAccessInvalidScopes: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEGitAccessInvalidScopes(
                f"Invalid scopes: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("needed_scopes", mode="before")
    def validate_needed_scopes(cls, value: JsonValue) -> List[str]:
        """Check that the needed scopes are a list of non-empty strings.

        Args:
            value (JsonValue): The raw needed scopes.

        Returns:
            List[str]: The stripped needed scopes, empty for ``None``.

        Raises:
            SEGitAccessInvalidNeededScopes: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEGitAccessInvalidNeededScopes(
                f"Invalid needed_scopes: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def missing_scopes(self) -> List[str]:
        """Give the needed scopes the credential lacks.

        Returns:
            List[str]: The needed scopes absent from the scopes, in the order of the needed scopes.
        """
        return [scope for scope in self.needed_scopes if scope not in self.scopes]
