from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.addition.exception import (
    SEAddAssigneesAnswerInvalidAddAssigneesToAssignable,
)
from hscaffold.model.extension.adapter.pm.github.payload.assignable.assignable import AssignablePayload


class AddAssigneesAnswer(GitHubAnswer):
    """The answer to the AddAssignees document: the issue with its new assignees.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        add_assignees_to_assignable (AssignablePayload): The issue with its new assignees.
    """

    DOCUMENT: ClassVar[str] = "AddAssignees"

    add_assignees_to_assignable: AssignablePayload = Field(description="The issue with its new assignees.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("add_assignees_to_assignable", mode="before")
    def validate_add_assignees_to_assignable(cls, value: JsonValue) -> JsonValue:
        """Check that the add assignees to assignable is an object.

        Args:
            value (JsonValue): The raw add assignees to assignable.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEAddAssigneesAnswerInvalidAddAssigneesToAssignable: If the value is not a AssignablePayload object.
        """
        if not isinstance(value, (dict, AssignablePayload)):
            raise SEAddAssigneesAnswerInvalidAddAssigneesToAssignable(
                f"Invalid add assignees to assignable: {value!r}.",
                "Must be a AssignablePayload object.",
            )
        return value
