from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.model import PmModel
from hscaffold.model.extension.adapter.pm.notion.user.exception import (
    SENotionUserInvalidEmail,
    SENotionUserInvalidId,
    SENotionUserInvalidName,
    SENotionUserInvalidPerson,
)


class NotionUser(PmModel):
    """One Notion user, the bot or a member.

    Attributes:
        id (str): Notion's id of the user.
        name (Optional[str]): The name of the user.
        email (Optional[str]): The email of a person.
        person (bool): Whether the user is a person.
    """

    id: str = Field(description="Notion's id of the user.")
    name: Optional[str] = Field(default=None, description="The name of the user.")
    email: Optional[str] = Field(default=None, description="The email of a person.")
    person: bool = Field(default=False, description="Whether the user is a person.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SENotionUserInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SENotionUserInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> Optional[str]:
        """Check that the name is absent or a string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            Optional[str]: The stripped name, or ``None``.

        Raises:
            SENotionUserInvalidName: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SENotionUserInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a string.",
            )
        return value.strip()

    @field_validator("email", mode="before")
    def validate_email(cls, value: JsonValue) -> Optional[str]:
        """Check that the email is absent or a non-empty string.

        Args:
            value (JsonValue): The raw email.

        Returns:
            Optional[str]: The stripped email, or ``None``.

        Raises:
            SENotionUserInvalidEmail: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SENotionUserInvalidEmail(
                f"Invalid email: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("person", mode="before")
    def validate_person(cls, value: JsonValue) -> bool:
        """Check that the person flag is a boolean, ``None`` becoming ``False``.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag.

        Raises:
            SENotionUserInvalidPerson: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SENotionUserInvalidPerson(
                f"Invalid person: {value!r}.",
                "Must be a boolean.",
            )
        return value
