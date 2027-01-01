from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.description.style.exception import (
    SEExtensionCommentStyleInvalidExtension,
    SEExtensionCommentStyleInvalidStyle,
)


class ExtensionCommentStyle(BaseModel):
    """How the files of one extension write a comment.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        extension (str): The file extension, never empty, kept as given.
        style (CommentStyle): The comment style of those files.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    extension: str = Field(description="The file extension.")
    style: CommentStyle = Field(description="The comment style of the files of the extension.")

    @field_validator("extension", mode="before")
    def validate_extension(cls, value: JsonValue) -> str:
        """Check that ``extension`` is a non-empty string, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The extension.

        Raises:
            SEExtensionCommentStyleInvalidExtension: If the value is no string or is empty.
        """
        if isinstance(value, str) and value:
            return value
        raise SEExtensionCommentStyleInvalidExtension(
            f"Invalid extension: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("style", mode="before")
    def validate_style(cls, value: JsonValue) -> CommentStyle:
        """Check that ``style`` is a comment style or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CommentStyle: The comment style.

        Raises:
            SEExtensionCommentStyleInvalidStyle: If the value is no comment style.
        """
        if isinstance(value, str) and value in list(CommentStyle):
            return CommentStyle(value)
        raise SEExtensionCommentStyleInvalidStyle(
            f"Invalid style: {value!r}.",  # noqa: E501
            f"Must be one of these styles: {', '.join(CommentStyle)}.",
        )
