from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.status.exception import (
    SEStatusValueNodeInvalidName,
)


class StatusValueNode(GitHubGraphqlModel):
    """The value of the Status field of a project item (``fieldValueByName``).

    Attributes:
        name (str): The name of the column of the item.
    """

    name: str = Field(description="The name of the column of the item.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEStatusValueNodeInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEStatusValueNodeInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
