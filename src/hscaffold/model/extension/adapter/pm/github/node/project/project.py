from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.project.exception import (
    SEProjectNodeInvalidField,
    SEProjectNodeInvalidId,
    SEProjectNodeInvalidTitle,
    SEProjectNodeInvalidUrl,
)
from hscaffold.model.extension.adapter.pm.github.node.project.field.field import StatusFieldNode


class ProjectNode(GitHubGraphqlModel):
    """A Projects (v2) board as the Projects and CreateProject documents select it.

    Attributes:
        id (str): The node id of the project.
        title (str): The title of the project.
        url (str): The web address of the project.
        field (Optional[StatusFieldNode]): The Status field of the project, if it is a single select field.
    """

    id: str = Field(description="The node id of the project.")
    title: str = Field(description="The title of the project.")
    url: str = Field(description="The web address of the project.")
    field: Optional[StatusFieldNode] = Field(default=None, description="The Status field of the project.")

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
            SEProjectNodeInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProjectNodeInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that the title is a non-empty string.

        Args:
            value (JsonValue): The raw title.

        Returns:
            str: The stripped title.

        Raises:
            SEProjectNodeInvalidTitle: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProjectNodeInvalidTitle(
                f"Invalid title: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> str:
        """Check that the url is a non-empty string.

        Args:
            value (JsonValue): The raw url.

        Returns:
            str: The stripped url.

        Raises:
            SEProjectNodeInvalidUrl: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProjectNodeInvalidUrl(
                f"Invalid url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("field", mode="before")
    def validate_field(cls, value: JsonValue) -> JsonValue:
        """Check that the field is absent or an object.

        Args:
            value (JsonValue): The raw field.

        Returns:
            JsonValue: The object unchanged, for pydantic to build, or ``None``.

        Raises:
            SEProjectNodeInvalidField: If the value is neither ``None`` nor a StatusFieldNode object.

        Notes:
            - A node of a type the fragment does not select is sent as an empty object, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, StatusFieldNode)):
            raise SEProjectNodeInvalidField(
                f"Invalid field: {value!r}.",
                "Must be a StatusFieldNode object or null.",
            )
        return value
