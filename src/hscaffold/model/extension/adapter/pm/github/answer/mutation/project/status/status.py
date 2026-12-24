from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.status.exception import (
    SESetStatusAnswerInvalidUpdateProjectV2ItemFieldValue,
)
from hscaffold.model.extension.adapter.pm.github.payload.status.status import StatusPayload


class SetStatusAnswer(GitHubAnswer):
    """The answer to the SetStatus document: the project item whose Status was set.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        update_project_v2_item_field_value (StatusPayload): The project item whose Status was set.
    """

    DOCUMENT: ClassVar[str] = "SetStatus"

    update_project_v2_item_field_value: StatusPayload = Field(description="The project item whose Status was set.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("update_project_v2_item_field_value", mode="before")
    def validate_update_project_v2_item_field_value(cls, value: JsonValue) -> JsonValue:
        """Check that the update project v2 item field value is an object.

        Args:
            value (JsonValue): The raw update project v2 item field value.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SESetStatusAnswerInvalidUpdateProjectV2ItemFieldValue: If the value is not a StatusPayload object.
        """
        if not isinstance(value, (dict, StatusPayload)):
            raise SESetStatusAnswerInvalidUpdateProjectV2ItemFieldValue(
                f"Invalid update project v2 item field value: {value!r}.",
                "Must be a StatusPayload object.",
            )
        return value
