from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.mockup.drawing.exception import (
    SEMockupDrawingInvalidHtml,
)


class MockupDrawing(BaseModel):
    """The answer of the agent that draws one mock-up.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        html (str): The HTML of the mock-up, as the agent gave it.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    html: str = Field(description="The HTML of the mock-up, as the agent gave it.")

    @field_validator("html", mode="before")
    def validate_html(cls, value: JsonValue) -> str:
        """Check that ``html`` is a string that is not blank, and keep it as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The document, unchanged.

        Raises:
            SEMockupDrawingInvalidHtml: If the value is no string or is blank.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEMockupDrawingInvalidHtml(
                f"Invalid html: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value
