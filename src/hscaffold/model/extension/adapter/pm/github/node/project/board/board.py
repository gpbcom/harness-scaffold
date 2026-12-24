from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.page.page import NodePage
from hscaffold.model.extension.adapter.pm.github.node.project.board.exception import (
    SEBoardNodeInvalidItems,
)
from hscaffold.model.extension.adapter.pm.github.node.project.item.item import ProjectItemNode


class BoardNode(GitHubGraphqlModel):
    """A project as the ProjectItems document reads it (``node`` on ``ProjectV2``): one page of its items.

    Attributes:
        items (NodePage[ProjectItemNode]): The page of the project's items.
    """

    items: NodePage[ProjectItemNode] = Field(description="The page of the project's items.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("items", mode="before")
    def validate_items(cls, value: JsonValue) -> JsonValue:
        """Check that the page of items is an object.

        Args:
            value (JsonValue): The raw items.

        Returns:
            JsonValue: The value unchanged, for pydantic to build.

        Raises:
            SEBoardNodeInvalidItems: If the value is not an object.
        """
        if not isinstance(value, (dict, NodePage)):
            raise SEBoardNodeInvalidItems(
                f"Invalid items: {value!r}.",
                "Must be a NodePage[ProjectItemNode] object.",
            )
        return value
