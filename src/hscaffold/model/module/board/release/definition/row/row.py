from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.board.release.definition.row.exception import (
    SEReleaseRowInvalidArtefacts,
    SEReleaseRowInvalidLine,
    SEReleaseRowInvalidName,
    SEReleaseRowInvalidReachedWhen,
    SEReleaseRowInvalidVersion,
)


class ReleaseRow(BaseModel):
    """One raw row of the releases table, its cells as written (E-F6-05).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        LINE_MIN (ClassVar[int]): The smallest line number.
        line (int): The line of the row in its page, from ``LINE_MIN``.
        version (str): The cell of the version.
        name (str): The cell of the name.
        reached_when (str): The cell of the step that reaches the release.
        artefacts (str): The cell of the artefacts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    LINE_MIN: ClassVar[int] = 1

    line: int = Field(description="The line of the row in its page.")
    version: str = Field(default="", description="The cell of the version.")
    name: str = Field(default="", description="The cell of the name.")
    reached_when: str = Field(default="", description="The cell of the step that reaches the release.")
    artefacts: str = Field(default="", description="The cell of the artefacts.")

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer from ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SEReleaseRowInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEReleaseRowInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` is a string and strip it, ``None`` giving the empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped cell.

        Raises:
            SEReleaseRowInvalidVersion: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEReleaseRowInvalidVersion(f"Invalid version: {value!r}.", "Must be a string.")
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a string and strip it, ``None`` giving the empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped cell.

        Raises:
            SEReleaseRowInvalidName: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEReleaseRowInvalidName(f"Invalid name: {value!r}.", "Must be a string.")
        return value.strip()

    @field_validator("reached_when", mode="before")
    def validate_reached_when(cls, value: JsonValue) -> str:
        """Check that ``reached_when`` is a string and strip it, ``None`` giving the empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped cell.

        Raises:
            SEReleaseRowInvalidReachedWhen: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEReleaseRowInvalidReachedWhen(f"Invalid reached_when: {value!r}.", "Must be a string.")
        return value.strip()

    @field_validator("artefacts", mode="before")
    def validate_artefacts(cls, value: JsonValue) -> str:
        """Check that ``artefacts`` is a string and strip it, ``None`` giving the empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped cell.

        Raises:
            SEReleaseRowInvalidArtefacts: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEReleaseRowInvalidArtefacts(f"Invalid artefacts: {value!r}.", "Must be a string.")
        return value.strip()
