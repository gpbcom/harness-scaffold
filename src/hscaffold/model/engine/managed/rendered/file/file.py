from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.rendered.file.exception import (
    SERenderedFileInvalidTemplateId,
    SERenderedFileInvalidTemplateVersion,
    SERenderedFileInvalidText,
)


class RenderedFile(BaseModel):
    """The text a template renders to, with the id and version of the template that produced it.

    Attributes:
        text (str): The rendered content, kept byte for byte.
        template_id (str): The id of the template that produced it.
        template_version (str): The version of that template.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str = Field(description="The rendered content, kept byte for byte.")
    template_id: str = Field(description="The id of the template that produced the text.")
    template_version: str = Field(description="The version of the template that produced the text.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a string, empty or not, and keep it as it is.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, never stripped.

        Raises:
            SERenderedFileInvalidText: If the value is no string.
        """
        if not isinstance(value, str):
            raise SERenderedFileInvalidText(f"Invalid text: {value!r}.", "Must be a string.")
        return value

    @field_validator("template_id", mode="before")
    def validate_template_id(cls, value: JsonValue) -> str:
        """Check that ``template_id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SERenderedFileInvalidTemplateId: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERenderedFileInvalidTemplateId(f"Invalid template_id: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("template_version", mode="before")
    def validate_template_version(cls, value: JsonValue) -> str:
        """Check that ``template_version`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SERenderedFileInvalidTemplateVersion: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERenderedFileInvalidTemplateVersion(
                f"Invalid template_version: {value!r}.", "Must be a non-empty string."
            )
        return value.strip()
