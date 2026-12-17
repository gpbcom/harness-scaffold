from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.model import PmModel
from hscaffold.model.extension.adapter.pm.tool.account.exception import (
    SEToolAccountInvalidDisplayName,
    SEToolAccountInvalidHandle,
    SEToolAccountInvalidId,
)


class ToolAccount(PmModel):
    """The tool's account of a person, never a token.

    Attributes:
        id (str): The tool's id of the account.
        display_name (str): The name the tool shows for the account.
        handle (Optional[str]): The team.people handle the account matches.
    """

    id: str = Field(description="The tool's id of the account.")
    display_name: str = Field(description="The name the tool shows for the account.")
    handle: Optional[str] = Field(default=None, description="The team.people handle the account matches.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SEToolAccountInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEToolAccountInvalidId(
                f"Invalid id: {value!r}.",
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
            SEToolAccountInvalidDisplayName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEToolAccountInvalidDisplayName(
                f"Invalid display name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("handle", mode="before")
    def validate_handle(cls, value: JsonValue) -> Optional[str]:
        """Check that the handle is absent or a non-empty string.

        Args:
            value (JsonValue): The raw handle.

        Returns:
            Optional[str]: The stripped handle, or ``None``.

        Raises:
            SEToolAccountInvalidHandle: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEToolAccountInvalidHandle(
                f"Invalid handle: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
