from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.screen.answer.exception import SEDrawingAnswerInvalidPage


class DrawingAnswer(BaseModel):
    """The structured result of the screen drawer's one-shot call (REQ-T06-20, D59).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        page (str): The specification page the agent drew, stripped.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    page: str = Field(description="The specification page the agent drew, stripped.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> str:
        """Check that ``page`` is a non-blank string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped page.

        Raises:
            SEDrawingAnswerInvalidPage: If the value is not a string, or is blank.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEDrawingAnswerInvalidPage(f"Invalid page: {value!r}.", "Must be a non-empty string.")
        return value.strip()
