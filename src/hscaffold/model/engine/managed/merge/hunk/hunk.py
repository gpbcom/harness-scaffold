from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind
from hscaffold.model.engine.managed.merge.hunk.exception import (
    SEMergeHunkInvalidBaseLines,
    SEMergeHunkInvalidEngineLines,
    SEMergeHunkInvalidKind,
    SEMergeHunkInvalidStartLine,
    SEMergeHunkInvalidTeamLines,
)


class MergeHunk(BaseModel):
    """One hunk of a three-way merge: the lines of the base, the team and the engine.

    Attributes:
        START_LINE_MIN (int): The smallest ``start_line``.
        kind (MergeHunkKind): Whether the hunk merged cleanly or both sides overlap.
        start_line (int): The 1-based line of the base where the hunk starts, or one past the end for an insertion.
        base_lines (List[str]): The base lines, each with its newline.
        team_lines (List[str]): The team's lines, each with its newline.
        engine_lines (List[str]): The engine's lines, each with its newline.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    START_LINE_MIN: ClassVar[int] = 1

    kind: MergeHunkKind = Field(description="Whether the hunk merged cleanly or both sides overlap.")
    start_line: int = Field(description="The 1-based line of the base where the hunk starts.")
    base_lines: List[str] = Field(default_factory=list, description="The base lines, each with its newline.")
    team_lines: List[str] = Field(default_factory=list, description="The team's lines, each with its newline.")
    engine_lines: List[str] = Field(default_factory=list, description="The engine's lines, each with its newline.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> MergeHunkKind:
        """Check that ``kind`` is a hunk kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            MergeHunkKind: The kind.

        Raises:
            SEMergeHunkInvalidKind: If the value is no hunk kind.
        """
        if isinstance(value, MergeHunkKind):
            return value
        allowed = [kind.value for kind in MergeHunkKind]
        if isinstance(value, str) and value in allowed:
            return MergeHunkKind(value)
        raise SEMergeHunkInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("start_line", mode="before")
    def validate_start_line(cls, value: JsonValue) -> int:
        """Check that ``start_line`` is an int of at least ``START_LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SEMergeHunkInvalidStartLine: If the value is no int, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.START_LINE_MIN:
            raise SEMergeHunkInvalidStartLine(
                f"Invalid start_line: {value!r}.", f"Must be an int of at least {cls.START_LINE_MIN}."
            )
        return value

    @field_validator("base_lines", mode="before")
    def validate_base_lines(cls, value: JsonValue) -> List[str]:
        """Check that ``base_lines`` is a list of strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The lines, ``[]`` for ``None``.

        Raises:
            SEMergeHunkInvalidBaseLines: If the value is no list of strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(line, str) for line in value):
            raise SEMergeHunkInvalidBaseLines(f"Invalid base_lines: {value!r}.", "Must be a list of strings.")
        return [str(line) for line in value]

    @field_validator("team_lines", mode="before")
    def validate_team_lines(cls, value: JsonValue) -> List[str]:
        """Check that ``team_lines`` is a list of strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The lines, ``[]`` for ``None``.

        Raises:
            SEMergeHunkInvalidTeamLines: If the value is no list of strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(line, str) for line in value):
            raise SEMergeHunkInvalidTeamLines(f"Invalid team_lines: {value!r}.", "Must be a list of strings.")
        return [str(line) for line in value]

    @field_validator("engine_lines", mode="before")
    def validate_engine_lines(cls, value: JsonValue) -> List[str]:
        """Check that ``engine_lines`` is a list of strings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The lines, ``[]`` for ``None``.

        Raises:
            SEMergeHunkInvalidEngineLines: If the value is no list of strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(line, str) for line in value):
            raise SEMergeHunkInvalidEngineLines(f"Invalid engine_lines: {value!r}.", "Must be a list of strings.")
        return [str(line) for line in value]

    @property
    def kept_lines(self) -> List[str]:
        """The lines the merge keeps for this hunk.

        Returns:
            List[str]: The lines the merge keeps for this hunk.
        """
        if self.kind == MergeHunkKind.MERGED and self.team_lines == self.base_lines:
            return self.engine_lines
        return self.team_lines

    @property
    def is_engine_change(self) -> bool:
        """Whether the engine changed these lines from the base.

        Returns:
            bool: Whether the engine changed these lines from the base.
        """
        return self.engine_lines != self.base_lines
