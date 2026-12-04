from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.managed.templates.exceptions import (
    SETemplateInvalidId,
    SETemplateInvalidPath,
    SETemplateInvalidVersion,
)


class Template(BaseModel):
    """One template of the engine, with its version and the file it is read from.

    Attributes:
        id (str): The template's id, as the manifest records it.
        version (str): The template's version.
        path (Path): The template file on disk.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(description="The template's id, as the manifest records it.")
    version: str = Field(description="The template's version.")
    path: Path = Field(description="The template file on disk.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SETemplateInvalidId: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SETemplateInvalidId(f"Invalid id: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that ``version`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SETemplateInvalidVersion: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SETemplateInvalidVersion(f"Invalid version: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> Union[Path, str]:
        """Check that ``path`` is a path or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Union[Path, str]: The path as it is, or the stripped string that Pydantic turns into a path.

        Notes:
            - A string is returned stripped, not as a ``Path``, so that Pydantic converts it in JSON mode too.

        Raises:
            SETemplateInvalidPath: If the value is neither a path nor a non-empty string.
        """
        if isinstance(value, Path):
            return value
        if not isinstance(value, str) or not value.strip():
            raise SETemplateInvalidPath(f"Invalid path: {value!r}.", "Must be a path or a non-empty string.")
        return value.strip()
