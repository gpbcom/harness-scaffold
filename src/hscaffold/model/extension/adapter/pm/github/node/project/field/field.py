from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.project.field.exception import (
    SEStatusFieldNodeInvalidId,
    SEStatusFieldNodeInvalidOptions,
)
from hscaffold.model.extension.adapter.pm.github.node.project.field.option.option import StatusOptionNode


class StatusFieldNode(GitHubGraphqlModel):
    """The Status field of a project (``field(name: "Status")`` on ``ProjectV2SingleSelectField``).

    Attributes:
        id (str): The node id of the field.
        options (List[StatusOptionNode]): The options of the field, the columns of the board.
    """

    id: str = Field(description="The node id of the field.")
    options: List[StatusOptionNode] = Field(default_factory=list, description="The options of the field.")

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
            SEStatusFieldNodeInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEStatusFieldNodeInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> JsonValue:
        """Check that the options are a list of objects.

        Args:
            value (JsonValue): The raw options.

        Returns:
            JsonValue: The list unchanged, for pydantic to build, empty for ``None``.

        Raises:
            SEStatusFieldNodeInvalidOptions: If the value is not a list of StatusOptionNode objects.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (dict, StatusOptionNode)) for item in value):
            raise SEStatusFieldNodeInvalidOptions(
                f"Invalid options: {value!r}.",
                "Must be a list of StatusOptionNode objects.",
            )
        return value
