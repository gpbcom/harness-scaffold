from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.budget.cap.exception import (
    SESessionCapInvalidCapBytes,
    SESessionCapInvalidPath,
    SESessionCapInvalidTool,
)


class SessionCap(BaseModel):
    """The documented cap of one chosen AI tool on the bytes it loads at a session start.

    Attributes:
        CAP_BYTES_MIN (ClassVar[int]): The smallest cap, in bytes.
        tool (str): The ID of the tool whose cap it is.
        path (str): The project-relative POSIX path of the file the tool loads.
        cap_bytes (int): The most bytes the tool loads at a session start.
    """

    CAP_BYTES_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    tool: str = Field(description="The ID of the tool whose cap it is.")
    path: str = Field(description="The project-relative POSIX path of the file the tool loads.")
    cap_bytes: int = Field(description="The most bytes the tool loads at a session start.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> str:
        """Check that ``tool`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped tool ID.

        Raises:
            SESessionCapInvalidTool: If the value is no string or is blank.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESessionCapInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESessionCapInvalidPath: If the value is no string or is blank.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESessionCapInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("cap_bytes", mode="before")
    def validate_cap_bytes(cls, value: JsonValue) -> int:
        """Check that ``cap_bytes`` is an integer of at least ``CAP_BYTES_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The cap.

        Raises:
            SESessionCapInvalidCapBytes: If the value is a boolean, no integer or below the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.CAP_BYTES_MIN:
            raise SESessionCapInvalidCapBytes(
                f"Invalid cap_bytes: {value!r}.", f"Must be an integer of at least {cls.CAP_BYTES_MIN}."
            )
        return value
