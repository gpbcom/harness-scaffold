from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.scenario.text.exception import SESpecTextInvalidSpecId, SESpecTextInvalidText


class SpecText(BaseModel):
    """The text of the specification pages that carry one ID.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        spec_id (str): The specification ID.
        text (str): The text of its pages.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    spec_id: str = Field(description="The specification ID.")
    text: str = Field(description="The text of the pages that carry the ID.")

    @field_validator("spec_id", mode="before")
    def validate_spec_id(cls, value: JsonValue) -> str:
        """Check that ``spec_id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ID.

        Raises:
            SESpecTextInvalidSpecId: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SESpecTextInvalidSpecId(
                f"Invalid spec_id: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SESpecTextInvalidText: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SESpecTextInvalidText(
                f"Invalid text: {type(value).__name__}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()
