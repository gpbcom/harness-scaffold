from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.model import GitHubGraphqlModel
from hscaffold.model.extension.adapter.pm.github.node.issue.issue import IssueNode
from hscaffold.model.extension.adapter.pm.github.payload.assignable.exception import (
    SEAssignablePayloadInvalidAssignable,
)


class AssignablePayload(GitHubGraphqlModel):
    """The payload of AddAssignees and RemoveAssignees: the assignable, an issue, as it now is.

    Attributes:
        assignable (IssueNode): The assignable, an issue, as it now is.
    """

    assignable: IssueNode = Field(description="The assignable, an issue, as it now is.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("assignable", mode="before")
    def validate_assignable(cls, value: JsonValue) -> JsonValue:
        """Check that the assignable is an object.

        Args:
            value (JsonValue): The raw assignable.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEAssignablePayloadInvalidAssignable: If the value is not a IssueNode object.
        """
        if not isinstance(value, (dict, IssueNode)):
            raise SEAssignablePayloadInvalidAssignable(
                f"Invalid assignable: {value!r}.",
                "Must be a IssueNode object.",
            )
        return value
