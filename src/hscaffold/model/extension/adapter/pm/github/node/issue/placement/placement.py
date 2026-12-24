from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.issue.placement.exception import (
    SEPlacementNodeInvalidFieldValueByName,
    SEPlacementNodeInvalidId,
    SEPlacementNodeInvalidProject,
)
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from hscaffold.model.extension.adapter.pm.github.node.status.status import StatusValueNode


class PlacementNode(GitHubGraphqlModel):
    """One entry of an issue on a project.

    Attributes:
        id (str): The id of the project item.
        project (ReferenceNode): The project of the item.
        field_value_by_name (Optional[StatusValueNode]): The Status value of the item, if set.
    """

    id: str = Field(description="The id of the project item.")
    project: ReferenceNode = Field(description="The project of the item.")
    field_value_by_name: Optional[StatusValueNode] = Field(
        default=None, description="The Status value of the item, if set."
    )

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
            SEPlacementNodeInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPlacementNodeInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("project", mode="before")
    def validate_project(cls, value: JsonValue) -> JsonValue:
        """Check that the project is an object.

        Args:
            value (JsonValue): The raw project.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEPlacementNodeInvalidProject: If the value is not a ReferenceNode object.
        """
        if not isinstance(value, (dict, ReferenceNode)):
            raise SEPlacementNodeInvalidProject(
                f"Invalid project: {value!r}.",
                "Must be a ReferenceNode object.",
            )
        return value

    @field_validator("field_value_by_name", mode="before")
    def validate_field_value_by_name(cls, value: JsonValue) -> JsonValue:
        """Check that the field value by name is absent or an object.

        Args:
            value (JsonValue): The raw field value by name.

        Returns:
            JsonValue: The object unchanged, for pydantic to build, or ``None``.

        Raises:
            SEPlacementNodeInvalidFieldValueByName: If the value is neither ``None`` nor a StatusValueNode object.

        Notes:
            - A node of a type the fragment does not select is sent as an empty object, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, StatusValueNode)):
            raise SEPlacementNodeInvalidFieldValueByName(
                f"Invalid field value by name: {value!r}.",
                "Must be a StatusValueNode object or null.",
            )
        return value
