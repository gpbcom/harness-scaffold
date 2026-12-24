from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.removal.exception import (
    SERemoveAssigneesAnswerInvalidRemoveAssigneesFromAssignable,
)
from hscaffold.model.extension.adapter.pm.github.payload.assignable.assignable import AssignablePayload


class RemoveAssigneesAnswer(GitHubAnswer):
    """The answer to the RemoveAssignees document: the issue without the assignees removed.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        remove_assignees_from_assignable (AssignablePayload): The issue without the assignees removed.
    """

    DOCUMENT: ClassVar[str] = "RemoveAssignees"

    remove_assignees_from_assignable: AssignablePayload = Field(description="The issue without the assignees removed.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("remove_assignees_from_assignable", mode="before")
    def validate_remove_assignees_from_assignable(cls, value: JsonValue) -> JsonValue:
        """Check that the remove assignees from assignable is an object.

        Args:
            value (JsonValue): The raw remove assignees from assignable.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SERemoveAssigneesAnswerInvalidRemoveAssigneesFromAssignable: If the value is not a AssignablePayload object.
        """
        if not isinstance(value, (dict, AssignablePayload)):
            raise SERemoveAssigneesAnswerInvalidRemoveAssigneesFromAssignable(
                f"Invalid remove assignees from assignable: {value!r}.",
                "Must be a AssignablePayload object.",
            )
        return value
