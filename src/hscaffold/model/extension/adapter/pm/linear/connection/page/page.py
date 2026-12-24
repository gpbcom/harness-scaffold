from __future__ import annotations

# Standard library imports
from typing import Generic

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.connection.connection import LinearConnection, NodeT
from hscaffold.model.extension.adapter.pm.linear.connection.page.exception import SELinearPageInvalidPageInfo
from hscaffold.model.extension.adapter.pm.linear.connection.page.info.info import LinearPageInfo


class LinearPage(LinearConnection[NodeT], Generic[NodeT]):
    """One page of a GraphQL connection of Linear: its ``nodes`` and its ``pageInfo``.

    Attributes:
        page_info (LinearPageInfo): Whether another page follows, and the cursor it starts from.

    Notes:
        - Inherits ``nodes`` and ``validate_nodes`` from ``LinearConnection``.
        - Used where a document selects ``{ nodes { ... } pageInfo { hasNextPage endCursor } }``.
    """

    page_info: LinearPageInfo = Field(description="Whether another page follows, and the cursor it starts from.")

    @field_validator("page_info", mode="before")
    def validate_page_info(cls, value: JsonValue) -> LinearPageInfo:
        """Check that the page information is a ``LinearPageInfo`` or its mapping.

        Args:
            value (JsonValue): The raw page information.

        Returns:
            LinearPageInfo: The page information.

        Raises:
            SELinearPageInvalidPageInfo: If the value is neither a ``LinearPageInfo`` nor a mapping.
        """
        if isinstance(value, LinearPageInfo):
            return value
        if isinstance(value, dict):
            return LinearPageInfo.model_validate(value)
        raise SELinearPageInvalidPageInfo(
            f"Invalid page info: {value!r}.",
            "Must be a page information mapping.",
        )
