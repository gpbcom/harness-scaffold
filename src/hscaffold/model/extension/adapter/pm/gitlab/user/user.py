from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.gitlab.user.exception import (
    SEGitLabUserInvalidId,
    SEGitLabUserInvalidName,
    SEGitLabUserInvalidState,
    SEGitLabUserInvalidUsername,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class GitLabUser(PmModel):
    """A GitLab user.

    Attributes:
        ID_MIN (ClassVar[int]): The smallest ``id``.
        id (int): GitLab's id of the user.
        username (str): The user's GitLab username.
        name (Optional[str]): The name GitLab shows for the user.
        state (Optional[str]): GitLab's state of the user.
    """

    ID_MIN: ClassVar[int] = 1

    id: int = Field(description="GitLab's id of the user.")
    username: str = Field(description="The user's GitLab username.")
    name: Optional[str] = Field(default=None, description="The name GitLab shows for the user.")
    state: Optional[str] = Field(default=None, description="GitLab's state of the user.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> int:
        """Check that the id is an integer of 1 or more.

        Args:
            value (JsonValue): The raw id.

        Returns:
            int: The id.

        Raises:
            SEGitLabUserInvalidId: If the value is not an integer of 1 or more.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.ID_MIN:
            raise SEGitLabUserInvalidId(
                f"Invalid id: {value!r}.",
                f"Must be an integer of {cls.ID_MIN} or more.",
            )
        return value

    @field_validator("username", mode="before")
    def validate_username(cls, value: JsonValue) -> str:
        """Check that the username is a non-empty string.

        Args:
            value (JsonValue): The raw username.

        Returns:
            str: The stripped username.

        Raises:
            SEGitLabUserInvalidUsername: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabUserInvalidUsername(
                f"Invalid username: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> Optional[str]:
        """Check that the name is absent or a string, a blank one read as absent.

        Args:
            value (JsonValue): The raw name.

        Returns:
            Optional[str]: The stripped name, or ``None`` when it is absent or blank.

        Raises:
            SEGitLabUserInvalidName: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEGitLabUserInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a string.",
            )
        return value.strip() or None

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> Optional[str]:
        """Check that the state is absent or a non-empty string.

        Args:
            value (JsonValue): The raw state.

        Returns:
            Optional[str]: The stripped state, or ``None``.

        Raises:
            SEGitLabUserInvalidState: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEGitLabUserInvalidState(
                f"Invalid state: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
