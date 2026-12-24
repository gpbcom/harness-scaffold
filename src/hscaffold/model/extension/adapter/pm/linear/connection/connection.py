from __future__ import annotations

# Standard library imports
from typing import Generic, List, TypeVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.connection.exception import SELinearConnectionInvalidNodes
from hscaffold.model.extension.adapter.pm.linear.model import LinearModel

NodeT = TypeVar("NodeT", bound=LinearModel)


class LinearConnection(LinearModel, Generic[NodeT]):
    """One GraphQL connection of Linear read without its page information: its ``nodes`` only.

    Attributes:
        nodes (List[NodeT]): The nodes of the connection.

    Notes:
        - Parametrised by its node model: ``LinearConnection[LinearLabel]``.
        - Used where a document selects ``{ nodes { ... } }`` with no ``pageInfo``.
    """

    nodes: List[NodeT] = Field(description="The nodes of the connection.")

    @field_validator("nodes", mode="before")
    def validate_nodes(cls, value: JsonValue) -> List[JsonValue]:
        """Check that the nodes are a list.

        Args:
            value (JsonValue): The raw nodes.

        Returns:
            List[JsonValue]: The nodes, each then validated as the node model.

        Raises:
            SELinearConnectionInvalidNodes: If the value is not a list.
        """
        if not isinstance(value, list):
            raise SELinearConnectionInvalidNodes(
                f"Invalid nodes: {value!r}.",
                "Must be a list.",
            )
        return value
