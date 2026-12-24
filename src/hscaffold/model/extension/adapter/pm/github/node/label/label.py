from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.label.exception import (
    SELabelNodeInvalidId,
    SELabelNodeInvalidName,
)


class LabelNode(GitHubGraphqlModel):
    """A label as the documents select it (``Repository``, ``CreateLabel``, an issue's ``labels``).

    Attributes:
        id (str): The node id of the label.
        name (str): The name of the label.
    """

    id: str = Field(description="The node id of the label.")
    name: str = Field(description="The name of the label.")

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
            SELabelNodeInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELabelNodeInvalidId(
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
            SELabelNodeInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELabelNodeInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
