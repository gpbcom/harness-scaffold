from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.user.exception import (
    SEUserNodeInvalidId,
    SEUserNodeInvalidLogin,
    SEUserNodeInvalidName,
)


class UserNode(GitHubGraphqlModel):
    """A GitHub user as the documents select it (``viewer``, ``user``, an issue's ``assignees``).

    Attributes:
        id (str): The node id of the user.
        login (str): The login of the user.
        name (Optional[str]): The display name of the user, if set.
    """

    id: str = Field(description="The node id of the user.")
    login: str = Field(description="The login of the user.")
    name: Optional[str] = Field(default=None, description="The display name of the user, if set.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SEUserNodeInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEUserNodeInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("login", mode="before")
    def validate_login(cls, value: JsonValue) -> str:
        """Check that the login is a non-empty string.

        Args:
            value (JsonValue): The raw login.

        Returns:
            str: The stripped login.

        Raises:
            SEUserNodeInvalidLogin: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEUserNodeInvalidLogin(
                f"Invalid login: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> Optional[str]:
        """Check that the name is absent or a string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            Optional[str]: The stripped name, or ``None`` when it is absent or blank.

        Raises:
            SEUserNodeInvalidName: If the value is neither ``None`` nor a string.

        Notes:
            - GitHub sends an empty name for a user who set none, so a blank name becomes ``None``.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SEUserNodeInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a string or null.",
            )
        return value.strip() or None
