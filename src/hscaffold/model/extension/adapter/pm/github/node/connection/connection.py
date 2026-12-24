from __future__ import annotations

# Standard library imports
from typing import Generic, List, TypeVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.connection.exception import SENodeConnectionInvalidNodes

NodeT = TypeVar("NodeT", bound=GitHubGraphqlModel)


class NodeConnection(GitHubGraphqlModel, Generic[NodeT]):
    """A GraphQL connection read in one request, without paging.

    Attributes:
        nodes (List[NodeT]): The nodes of the connection.

    Notes:
        - Reads an issue's ``assignees``, ``labels`` and ``projectItems``.
    """

    nodes: List[NodeT] = Field(default_factory=list, description="The nodes of the connection.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("nodes", mode="before")
    def validate_nodes(cls, value: JsonValue) -> JsonValue:
        """Check that the nodes are a list of objects.

        Args:
            value (JsonValue): The raw nodes.

        Returns:
            JsonValue: The list unchanged, for pydantic to build, empty for ``None``.

        Raises:
            SENodeConnectionInvalidNodes: If the value is not a list of objects.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(node, (dict, GitHubGraphqlModel)) for node in value):
            raise SENodeConnectionInvalidNodes(
                f"Invalid nodes: {value!r}.",
                "Must be a list of NodeT objects.",
            )
        return value
