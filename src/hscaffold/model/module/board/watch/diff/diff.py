from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.board.watch.diff.exception import SEFixDiffInvalidFiles, SEFixDiffInvalidLines


class FixDiff(BaseModel):
    """The size of the diff of a fix round (bound 5 of BR-F6-08).

    Attributes:
        LINES_MIN (ClassVar[int]): The fewest lines a diff changes.
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads aliases and field names.
        files (List[str]): The paths changed, with forward slashes, each once.
        lines (int): The lines added plus the lines removed.
    """

    LINES_MIN: ClassVar[int] = 0

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    files: List[str] = Field(default=[], description="The paths changed, with forward slashes, each once.")
    lines: int = Field(default=0, description="The lines added plus the lines removed.")

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` is a list of paths, normalise each and drop the duplicates in order.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths with forward slashes, each once.

        Raises:
            SEFixDiffInvalidFiles: If the value is refused.
        """
        if value is None:
            return []
        must = "Must be a list of non-empty paths."
        if not isinstance(value, (list, tuple)):
            raise SEFixDiffInvalidFiles(f"Invalid files: {value!r}.", must)
        paths = [item.strip().replace("\\", "/") for item in value if isinstance(item, str) and item.strip()]
        if len(paths) != len(value):
            raise SEFixDiffInvalidFiles(f"Invalid files: {value!r}.", must)
        return list(dict.fromkeys(paths))

    @field_validator("lines", mode="before")
    def validate_lines(cls, value: JsonValue) -> int:
        """Check that ``lines`` is an integer of at least ``LINES_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number of lines, ``LINES_MIN`` for ``None``.

        Raises:
            SEFixDiffInvalidLines: If the value is refused.
        """
        if value is None:
            return cls.LINES_MIN
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINES_MIN:
            raise SEFixDiffInvalidLines(
                f"Invalid lines: {value!r}.", f"Must be an integer of at least {cls.LINES_MIN}."
            )
        return value

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def file_count(self) -> int:
        """Count the files changed.

        Returns:
            int: The number of paths in ``files``.
        """
        return len(self.files)
