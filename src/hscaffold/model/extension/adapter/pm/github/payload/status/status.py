from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from hscaffold.model.extension.adapter.pm.github.payload.status.exception import (
    SEStatusPayloadInvalidProjectV2Item,
)


class StatusPayload(GitHubGraphqlModel):
    """The payload of SetStatus: the project item whose Status was set.

    Attributes:
        project_v2_item (ReferenceNode): The project item whose Status was set.
    """

    project_v2_item: ReferenceNode = Field(description="The project item whose Status was set.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("project_v2_item", mode="before")
    def validate_project_v2_item(cls, value: JsonValue) -> JsonValue:
        """Check that the project v2 item is an object.

        Args:
            value (JsonValue): The raw project v2 item.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEStatusPayloadInvalidProjectV2Item: If the value is not a ReferenceNode object.
        """
        if not isinstance(value, (dict, ReferenceNode)):
            raise SEStatusPayloadInvalidProjectV2Item(
                f"Invalid project v2 item: {value!r}.",
                "Must be a ReferenceNode object.",
            )
        return value
