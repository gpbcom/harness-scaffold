from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.account.exception import (
    SELinearAccountInvalidDisplayName,
    SELinearAccountInvalidEmail,
    SELinearAccountInvalidId,
    SELinearAccountInvalidName,
)
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel


class LinearAccount(LinearModel):
    """One Linear user as the viewer and an issue's assignee are selected: ``{ id name displayName email }``.

    Attributes:
        id (str): Linear's id of the user.
        name (str): The full name of the user.
        display_name (str): The display name of the user.
        email (str): The email address of the user.

    Notes:
        - Never holds a token. ``email`` is read only to match a handle.
    """

    id: str = Field(description="Linear's id of the user.")
    name: str = Field(description="The full name of the user.")
    display_name: str = Field(description="The display name of the user.")
    email: str = Field(description="The email address of the user.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SELinearAccountInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearAccountInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SELinearAccountInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearAccountInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("display_name", mode="before")
    def validate_display_name(cls, value: JsonValue) -> str:
        """Check that the display name is a non-empty string.

        Args:
            value (JsonValue): The raw display name.

        Returns:
            str: The stripped display name.

        Raises:
            SELinearAccountInvalidDisplayName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearAccountInvalidDisplayName(
                f"Invalid display name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("email", mode="before")
    def validate_email(cls, value: JsonValue) -> str:
        """Check that the email is a non-empty string.

        Args:
            value (JsonValue): The raw email.

        Returns:
            str: The stripped email.

        Raises:
            SELinearAccountInvalidEmail: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELinearAccountInvalidEmail(
                f"Invalid email: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
