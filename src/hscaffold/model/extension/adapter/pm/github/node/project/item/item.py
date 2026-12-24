from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.issue.issue import IssueNode
from hscaffold.model.extension.adapter.pm.github.node.project.item.exception import (
    SEProjectItemNodeInvalidContent,
    SEProjectItemNodeInvalidFieldValueByName,
    SEProjectItemNodeInvalidId,
)
from hscaffold.model.extension.adapter.pm.github.node.status.status import StatusValueNode


class ProjectItemNode(GitHubGraphqlModel):
    """One item of a project, as the ProjectItems document selects it.

    Attributes:
        id (str): The node id of the item.
        field_value_by_name (Optional[StatusValueNode]): The Status value of the item, if it has one.
        content (Optional[IssueNode]): The issue of the item, if the item is an issue.
    """

    id: str = Field(description="The node id of the item.")
    field_value_by_name: Optional[StatusValueNode] = Field(default=None, description="The Status value of the item.")
    content: Optional[IssueNode] = Field(default=None, description="The issue of the item.")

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
            SEProjectItemNodeInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProjectItemNodeInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("field_value_by_name", mode="before")
    def validate_field_value_by_name(cls, value: JsonValue) -> JsonValue:
        """Check that the field value by name is absent or an object.

        Args:
            value (JsonValue): The raw field value by name.

        Returns:
            JsonValue: The object unchanged, for pydantic to build, or ``None``.

        Raises:
            SEProjectItemNodeInvalidFieldValueByName: If the value is neither ``None`` nor a StatusValueNode object.

        Notes:
            - A node of a type the fragment does not select is sent as an empty object, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, StatusValueNode)):
            raise SEProjectItemNodeInvalidFieldValueByName(
                f"Invalid field value by name: {value!r}.",
                "Must be a StatusValueNode object or null.",
            )
        return value

    @field_validator("content", mode="before")
    def validate_content(cls, value: JsonValue) -> JsonValue:
        """Check that the content is absent or an object.

        Args:
            value (JsonValue): The raw content.

        Returns:
            JsonValue: The object unchanged, for pydantic to build, or ``None``.

        Raises:
            SEProjectItemNodeInvalidContent: If the value is neither ``None`` nor a IssueNode object.

        Notes:
            - A node of a type the fragment does not select is sent as an empty object, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, IssueNode)):
            raise SEProjectItemNodeInvalidContent(
                f"Invalid content: {value!r}.",
                "Must be a IssueNode object or null.",
            )
        return value
