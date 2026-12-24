from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.creation.exception import (
    SECreateLabelAnswerInvalidCreateLabel,
)
from hscaffold.model.extension.adapter.pm.github.payload.label.label import LabelPayload


class CreateLabelAnswer(GitHubAnswer):
    """The answer to the CreateLabel document: the label created.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        create_label (LabelPayload): The label created.
    """

    DOCUMENT: ClassVar[str] = "CreateLabel"

    create_label: LabelPayload = Field(description="The label created.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("create_label", mode="before")
    def validate_create_label(cls, value: JsonValue) -> JsonValue:
        """Check that the create label is an object.

        Args:
            value (JsonValue): The raw create label.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SECreateLabelAnswerInvalidCreateLabel: If the value is not a LabelPayload object.
        """
        if not isinstance(value, (dict, LabelPayload)):
            raise SECreateLabelAnswerInvalidCreateLabel(
                f"Invalid create label: {value!r}.",
                "Must be a LabelPayload object.",
            )
        return value
