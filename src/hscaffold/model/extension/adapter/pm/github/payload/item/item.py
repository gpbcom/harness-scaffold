from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from hscaffold.model.extension.adapter.pm.github.payload.item.exception import (
    SEItemPayloadInvalidItem,
)


class ItemPayload(GitHubGraphqlModel):
    """The payload of AddProjectItem: the project item of the issue.

    Attributes:
        item (ReferenceNode): The project item of the issue.
    """

    item: ReferenceNode = Field(description="The project item of the issue.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("item", mode="before")
    def validate_item(cls, value: JsonValue) -> JsonValue:
        """Check that the item is an object.

        Args:
            value (JsonValue): The raw item.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEItemPayloadInvalidItem: If the value is not a ReferenceNode object.
        """
        if not isinstance(value, (dict, ReferenceNode)):
            raise SEItemPayloadInvalidItem(
                f"Invalid item: {value!r}.",
                "Must be a ReferenceNode object.",
            )
        return value
