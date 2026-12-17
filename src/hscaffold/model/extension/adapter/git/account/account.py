from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.account.exception import (
    SEGitAccountInvalidDisplayName,
    SEGitAccountInvalidKind,
    SEGitAccountInvalidLogin,
)
from hscaffold.model.extension.adapter.git.enums import GitAccountKind


class GitAccount(BaseModel):
    """The account behind a credential, never a token.

    Attributes:
        login (str): The login of the account.
        display_name (Optional[str]): The name shown for the account.
        kind (GitAccountKind): Whether the account is a person or an automation.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    login: str = Field(description="The login of the account.")
    display_name: Optional[str] = Field(default=None, description="The name shown for the account.")
    kind: GitAccountKind = Field(
        default=GitAccountKind.PERSON, description="Whether the account is a person or an automation."
    )

    @field_validator("login", mode="before")
    def validate_login(cls, value: JsonValue) -> str:
        """Check that the login is a non-empty string.

        Args:
            value (JsonValue): The raw login.

        Returns:
            str: The stripped login.

        Raises:
            SEGitAccountInvalidLogin: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitAccountInvalidLogin(
                f"Invalid login: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("display_name", mode="before")
    def validate_display_name(cls, value: JsonValue) -> Optional[str]:
        """Check that the display name is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw display name.

        Returns:
            Optional[str]: The stripped display name, or ``None``.

        Raises:
            SEGitAccountInvalidDisplayName: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEGitAccountInvalidDisplayName(
                f"Invalid display_name: {value!r}.",
                "Must be None or a non-empty string.",
            )
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> GitAccountKind:
        """Check that the kind is a ``GitAccountKind`` or its string value.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            GitAccountKind: The kind, ``PERSON`` for ``None``.

        Raises:
            SEGitAccountInvalidKind: If the value is not a kind.
        """
        if value is None:
            return GitAccountKind.PERSON
        if isinstance(value, GitAccountKind):
            return value
        if isinstance(value, str) and value in {kind.value for kind in GitAccountKind}:
            return GitAccountKind(value)
        raise SEGitAccountInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of {', '.join(kind.value for kind in GitAccountKind)}.",
        )
