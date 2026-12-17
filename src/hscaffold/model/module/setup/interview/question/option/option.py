from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.question.option.exception import (
    SEQuestionOptionInvalidDescription,
    SEQuestionOptionInvalidId,
    SEQuestionOptionInvalidLabel,
    SEQuestionOptionInvalidProposedFrom,
    SEQuestionOptionInvalidRecommended,
)


class QuestionOption(BaseModel):
    """One option offered with a question.

    Attributes:
        FREE_ID (ClassVar[str]): The id reserved for the free answer, which no option may take.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        id (str): The id of the option, with no whitespace.
        label (str): The text shown for the option.
        description (Optional[str]): A longer explanation of the option.
        recommended (bool): Whether the option is the recommended one.
        proposed_from (Optional[str]): The source of the proposal, when the option is proposed.
    """

    FREE_ID: ClassVar[str] = "free"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    id: str = Field(description="The id of the option, with no whitespace.")
    label: str = Field(description="The text shown for the option.")
    description: Optional[str] = Field(default=None, description="A longer explanation of the option.")
    recommended: bool = Field(default=False, description="Whether the option is the recommended one.")
    proposed_from: Optional[str] = Field(default=None, description="The source of the proposal, if any.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a string with no whitespace and not the free id, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEQuestionOptionInvalidId: If the value is no string, is empty, holds whitespace or is the free id.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or len(text.split()) != 1 or text == cls.FREE_ID:
            raise SEQuestionOptionInvalidId(
                f"Invalid id: {value!r}.",
                f"Must be a non-empty string with no whitespace, other than {cls.FREE_ID!r}.",
            )
        return text

    @field_validator("label", mode="before")
    def validate_label(cls, value: JsonValue) -> str:
        """Check that ``label`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEQuestionOptionInvalidLabel: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEQuestionOptionInvalidLabel(f"Invalid label: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> Optional[str]:
        """Check that ``description`` is a non-empty string and strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEQuestionOptionInvalidDescription: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEQuestionOptionInvalidDescription(f"Invalid description: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("recommended", mode="before")
    def validate_recommended(cls, value: JsonValue) -> bool:
        """Check that ``recommended`` is a bool, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEQuestionOptionInvalidRecommended: If the value is no bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEQuestionOptionInvalidRecommended(f"Invalid recommended: {value!r}.", "Must be true or false.")
        return value

    @field_validator("proposed_from", mode="before")
    def validate_proposed_from(cls, value: JsonValue) -> Optional[str]:
        """Check that ``proposed_from`` is a non-empty string and strip it, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEQuestionOptionInvalidProposedFrom: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEQuestionOptionInvalidProposedFrom(
                f"Invalid proposed_from: {value!r}.", "Must be a non-empty string."
            )
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def is_proposed(self) -> bool:
        """Tell whether the option is a proposal.

        Returns:
            bool: ``True`` when ``proposed_from`` is set.
        """
        return self.proposed_from is not None
