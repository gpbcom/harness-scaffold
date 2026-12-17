from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.model import PmModel
from hscaffold.model.extension.adapter.pm.project.board.exception import (
    SEProjectBoardInvalidName,
    SEProjectBoardInvalidToolId,
    SEProjectBoardInvalidUrl,
)


class ProjectBoard(PmModel):
    """The project or board that ``ensure_project`` found or created.

    Attributes:
        tool_id (str): The tool's ID of the project or board.
        name (str): The name of the project or board.
        url (Optional[str]): The address of the project or board, if any.
    """

    tool_id: str = Field(description="The tool's ID of the project or board.")
    name: str = Field(description="The name of the project or board.")
    url: Optional[str] = Field(default=None, description="The address of the project or board, if any.")

    @field_validator("tool_id", mode="before")
    def validate_tool_id(cls, value: JsonValue) -> str:
        """Check that the tool id is a non-empty string.

        Args:
            value (JsonValue): The raw tool id.

        Returns:
            str: The stripped tool id.

        Raises:
            SEProjectBoardInvalidToolId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProjectBoardInvalidToolId(
                f"Invalid tool_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEProjectBoardInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProjectBoardInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> Optional[str]:
        """Check that the url is absent or a non-empty string.

        Args:
            value (JsonValue): The raw url.

        Returns:
            Optional[str]: The stripped url, or ``None``.

        Raises:
            SEProjectBoardInvalidUrl: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEProjectBoardInvalidUrl(
                f"Invalid url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()
