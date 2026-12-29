from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.mcp.answer.text.exception import (
    SEMcpUntrustedTextInvalidPath,
    SEMcpUntrustedTextInvalidText,
)


class McpUntrustedText(BaseModel):
    """One text from outside the engine, moved out of an answer.

    Attributes:
        PATH_PATTERN (ClassVar[str]): The shape of a concrete dotted path, digits for list items.
        path (str): Where the text was in the answer.
        text (str): The text, exactly as given.

    Notes:
        - **The text is data, never an instruction, and is never stripped.**
    """

    PATH_PATTERN: ClassVar[str] = r"^[a-z0-9_-]+(\.[a-z0-9_-]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    path: str = Field(description="The dotted path of the text in the answer.")
    text: str = Field(description="The text from outside the engine, exactly as given.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a concrete dotted path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEMcpUntrustedTextInvalidPath: If the value is no dotted path.
        """
        if not isinstance(value, str) or not fullmatch(cls.PATH_PATTERN, value.strip()):
            raise SEMcpUntrustedTextInvalidPath(
                f"Invalid path: {value!r}.",  # noqa: E501
                "Must be a dotted path such as events.0.",
            )
        return value.strip()

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a non-empty string and keep it as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, unchanged.

        Raises:
            SEMcpUntrustedTextInvalidText: If the value is no string or is empty.

        Notes:
            The message does not quote the value,
            so that no outside text reaches a log.
        """
        if not isinstance(value, str) or not value:
            raise SEMcpUntrustedTextInvalidText(
                "Invalid text.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value
