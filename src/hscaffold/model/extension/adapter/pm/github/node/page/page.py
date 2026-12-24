from __future__ import annotations

# Standard library imports
from typing import Generic, List, TypeVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.page.exception import (
    SENodePageInvalidNodes,
    SENodePageInvalidPageInfo,
)
from hscaffold.model.extension.adapter.pm.github.node.page.info.info import PageInfo

NodeT = TypeVar("NodeT", bound=GitHubGraphqlModel)


class NodePage(GitHubGraphqlModel, Generic[NodeT]):
    """One page of a paged GraphQL connection.

    Attributes:
        page_info (PageInfo): Whether a next page exists, and the cursor that reads it.
        nodes (List[NodeT]): The nodes of the page.
    """

    page_info: PageInfo = Field(description="Whether a next page exists, and the cursor that reads it.")
    nodes: List[NodeT] = Field(default_factory=list, description="The nodes of the page.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("page_info", mode="before")
    def validate_page_info(cls, value: JsonValue) -> JsonValue:
        """Check that the page info is an object.

        Args:
            value (JsonValue): The raw page info.

        Returns:
            JsonValue: The value unchanged, for pydantic to build.

        Raises:
            SENodePageInvalidPageInfo: If the value is not an object.
        """
        if not isinstance(value, (dict, PageInfo)):
            raise SENodePageInvalidPageInfo(
                f"Invalid page info: {value!r}.",
                "Must be a PageInfo object.",
            )
        return value

    @field_validator("nodes", mode="before")
    def validate_nodes(cls, value: JsonValue) -> JsonValue:
        """Check that the nodes are a list of objects.

        Args:
            value (JsonValue): The raw nodes.

        Returns:
            JsonValue: The list unchanged, for pydantic to build, empty for ``None``.

        Raises:
            SENodePageInvalidNodes: If the value is not a list of objects.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(node, (dict, GitHubGraphqlModel)) for node in value):
            raise SENodePageInvalidNodes(
                f"Invalid nodes: {value!r}.",
                "Must be a list of NodeT objects.",
            )
        return value
