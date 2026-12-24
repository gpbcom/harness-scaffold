from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.inference.convention.evidence.exception import (
    SEConventionEvidenceInvalidLine,
    SEConventionEvidenceInvalidPath,
)


class ConventionEvidence(BaseModel):
    """One file and line that shows an inferred convention (BR-F2-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        LINE_MIN (ClassVar[int]): The first line number of a file.
        path (str): The file's path relative to the project root, with ``/``.
        line (int): The line of the file.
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

    LINE_MIN: ClassVar[int] = 1

    path: str = Field(description="The file's path relative to the project root.")
    line: int = Field(description="The line of the file.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative POSIX path, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEConventionEvidenceInvalidPath: If the value is no string or no relative POSIX path.
        """
        if not isinstance(value, str) or not RelativePath().is_relative(value, allow_root=False):
            raise SEConventionEvidenceInvalidPath(f"Invalid path: {value!r}.", "Must be a relative POSIX path.")
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer of at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line.

        Raises:
            SEConventionEvidenceInvalidLine: If the value is no integer or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEConventionEvidenceInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value
