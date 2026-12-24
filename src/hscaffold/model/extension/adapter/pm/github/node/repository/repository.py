from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.label.label import LabelNode
from hscaffold.model.extension.adapter.pm.github.node.page.page import NodePage
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from hscaffold.model.extension.adapter.pm.github.node.repository.exception import (
    SERepositoryNodeInvalidId,
    SERepositoryNodeInvalidLabels,
    SERepositoryNodeInvalidOwner,
)


class RepositoryNode(GitHubGraphqlModel):
    """The repository as the Repository document reads it: its id, its owner and one page of its labels.

    Attributes:
        id (str): The node id of the repository.
        owner (ReferenceNode): The owner of the repository.
        labels (NodePage[LabelNode]): The page of the repository's labels.
    """

    id: str = Field(description="The node id of the repository.")
    owner: ReferenceNode = Field(description="The owner of the repository.")
    labels: NodePage[LabelNode] = Field(description="The page of the repository's labels.")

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
            SERepositoryNodeInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERepositoryNodeInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> JsonValue:
        """Check that the owner is an object.

        Args:
            value (JsonValue): The raw owner.

        Returns:
            JsonValue: The value unchanged, for pydantic to build.

        Raises:
            SERepositoryNodeInvalidOwner: If the value is not an object.
        """
        if not isinstance(value, (dict, ReferenceNode)):
            raise SERepositoryNodeInvalidOwner(
                f"Invalid owner: {value!r}.",
                "Must be a ReferenceNode object.",
            )
        return value

    @field_validator("labels", mode="before")
    def validate_labels(cls, value: JsonValue) -> JsonValue:
        """Check that the page of labels is an object.

        Args:
            value (JsonValue): The raw labels.

        Returns:
            JsonValue: The value unchanged, for pydantic to build.

        Raises:
            SERepositoryNodeInvalidLabels: If the value is not an object.
        """
        if not isinstance(value, (dict, NodePage)):
            raise SERepositoryNodeInvalidLabels(
                f"Invalid labels: {value!r}.",
                "Must be a NodePage[LabelNode] object.",
            )
        return value
