from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.removal.exception import (
    SERemoveLabelsAnswerInvalidRemoveLabelsFromLabelable,
)
from hscaffold.model.extension.adapter.pm.github.payload.mutation.mutation import MutationPayload


class RemoveLabelsAnswer(GitHubAnswer):
    """The answer to the RemoveLabels document: its client mutation id only.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        remove_labels_from_labelable (MutationPayload): The client mutation id of the removal.
    """

    DOCUMENT: ClassVar[str] = "RemoveLabels"

    remove_labels_from_labelable: MutationPayload = Field(description="The client mutation id of the removal.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("remove_labels_from_labelable", mode="before")
    def validate_remove_labels_from_labelable(cls, value: JsonValue) -> JsonValue:
        """Check that the remove labels from labelable is an object.

        Args:
            value (JsonValue): The raw remove labels from labelable.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SERemoveLabelsAnswerInvalidRemoveLabelsFromLabelable: If the value is not a MutationPayload object.
        """
        if not isinstance(value, (dict, MutationPayload)):
            raise SERemoveLabelsAnswerInvalidRemoveLabelsFromLabelable(
                f"Invalid remove labels from labelable: {value!r}.",
                "Must be a MutationPayload object.",
            )
        return value
