from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition
from hscaffold.model.module.setup.interview.topic.option.exception import (
    SETopicOptionInvalidAddedBy,
    SETopicOptionInvalidLabel,
    SETopicOptionInvalidRecommended,
)


class TopicOption(InterviewModel):
    """One option of a question of the catalogue.

    Attributes:
        LABEL_MAX (ClassVar[int]): The most characters a label holds.
        label (str): The text of the option.
        recommended (bool): Whether this is the recommended option, which comes first.
        added_by (Optional[str]): The pack that added the option, or None for the engine's own.
    """

    LABEL_MAX: ClassVar[int] = 200

    label: str = Field(description="The text of the option.")
    recommended: bool = Field(default=False, description="Whether this is the recommended option.")
    added_by: Optional[str] = Field(default=None, description="The pack that added the option.")

    @field_validator("label", mode="before")
    def validate_label(cls, value: JsonValue) -> str:
        """Check the label.

        Args:
            value (JsonValue): The raw label.

        Returns:
            str: The stripped label.

        Raises:
            SETopicOptionInvalidLabel: If it is not a string of 1 to 200 characters.
        """
        if isinstance(value, str) and 1 <= len(value.strip()) <= TopicOption.LABEL_MAX:
            return value.strip()
        raise SETopicOptionInvalidLabel(
            f"Invalid label: {value!r}.",
            f"Must be a text of 1 to {TopicOption.LABEL_MAX} characters.",
        )

    @field_validator("recommended", mode="before")
    def validate_recommended(cls, value: JsonValue) -> bool:
        """Check the recommended flag.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag, or False for None.

        Raises:
            SETopicOptionInvalidRecommended: If it is not a bool.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SETopicOptionInvalidRecommended(f"Invalid recommended: {value!r}.", "Must be true or false.")

    @field_validator("added_by", mode="before")
    def validate_added_by(cls, value: JsonValue) -> Optional[str]:
        """Check the pack that added the option.

        Args:
            value (JsonValue): The raw pack ID.

        Returns:
            Optional[str]: The pack ID, or None.

        Raises:
            SETopicOptionInvalidAddedBy: If it is not a pack ID.
        """
        if value is None:
            return None
        if isinstance(value, str) and TopicCondition.PACK_ID.match(value):
            return value
        raise SETopicOptionInvalidAddedBy(
            f"Invalid added-by: {value!r}.",
            "Must be a pack ID in lower case, with digits and hyphens.",
        )
