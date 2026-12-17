from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.engine.managed.merge.enums import MergeHunkKind
from hscaffold.model.engine.managed.merge.exception import (
    SEFileMergeInvalidBaseText,
    SEFileMergeInvalidEngineText,
    SEFileMergeInvalidHunks,
    SEFileMergeInvalidPath,
    SEFileMergeInvalidTeamText,
)
from hscaffold.model.engine.managed.merge.hunk.exception import SEInvalidMergeHunkException
from hscaffold.model.engine.managed.merge.hunk.hunk import MergeHunk


class FileMerge(BaseModel):
    """The three-way merge of one overridden managed file.

    Attributes:
        path (str): The file's path relative to the scope root, with ``/`` separators.
        base_text (str): The engine's previous render.
        team_text (str): The override's text.
        engine_text (str): The engine's new render.
        hunks (List[MergeHunk]): The hunks of the merge, sorted by start line.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    path: str = Field(description="The file's path relative to the scope root.")
    base_text: str = Field(default="", description="The engine's previous render.")
    team_text: str = Field(default="", description="The override's text.")
    engine_text: str = Field(default="", description="The engine's new render.")
    hunks: List[MergeHunk] = Field(default_factory=list, description="The hunks of the merge, sorted by start line.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path without ``..`` and normalise its separators.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path, with ``/`` separators.

        Raises:
            SEFileMergeInvalidPath: If the value is no string, is empty, is absolute or holds a ``..`` segment.
        """
        message = "Must be a non-empty relative path without a '..' segment."
        if not isinstance(value, str):
            raise SEFileMergeInvalidPath(f"Invalid path: {value!r}.", message)
        text = value.strip().replace("\\", "/")
        is_drive = len(text) >= 2 and text[0].isalpha() and text[1] == ":"
        if not text or text.startswith("/") or is_drive or ".." in text.split("/"):
            raise SEFileMergeInvalidPath(f"Invalid path: {value!r}.", message)
        return text

    @field_validator("base_text", mode="before")
    def validate_base_text(cls, value: JsonValue) -> str:
        """Check that ``base_text`` is a string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, ``""`` for ``None``.

        Raises:
            SEFileMergeInvalidBaseText: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEFileMergeInvalidBaseText(f"Invalid base_text: {value!r}.", "Must be a string.")
        return value

    @field_validator("team_text", mode="before")
    def validate_team_text(cls, value: JsonValue) -> str:
        """Check that ``team_text`` is a string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, ``""`` for ``None``.

        Raises:
            SEFileMergeInvalidTeamText: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEFileMergeInvalidTeamText(f"Invalid team_text: {value!r}.", "Must be a string.")
        return value

    @field_validator("engine_text", mode="before")
    def validate_engine_text(cls, value: JsonValue) -> str:
        """Check that ``engine_text`` is a string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, ``""`` for ``None``.

        Raises:
            SEFileMergeInvalidEngineText: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEFileMergeInvalidEngineText(f"Invalid engine_text: {value!r}.", "Must be a string.")
        return value

    @field_validator("hunks", mode="before")
    def validate_hunks(cls, value: JsonValue) -> List[MergeHunk]:
        """Check that ``hunks`` is a list of hunks or dicts, and sort it by start line.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[MergeHunk]: The hunks sorted by start line, ``[]`` for ``None``.

        Raises:
            SEFileMergeInvalidHunks: If the value is no list or an item is no valid hunk.
        """
        if value is None:
            return []
        message = "Must be a list of merge hunks."
        if not isinstance(value, list):
            raise SEFileMergeInvalidHunks(f"Invalid hunks: {value!r}.", message)
        hunks: List[MergeHunk] = []
        for item in value:
            if isinstance(item, MergeHunk):
                hunks.append(item)
            elif isinstance(item, dict):
                try:
                    hunks.append(MergeHunk.model_validate(item))
                except (ValidationError, SEInvalidMergeHunkException) as error:
                    raise SEFileMergeInvalidHunks(f"Invalid hunks: {value!r}.", message) from error
            else:
                raise SEFileMergeInvalidHunks(f"Invalid hunks: {value!r}.", message)
        return sorted(hunks, key=lambda hunk: hunk.start_line)

    @property
    def merged_hunks(self) -> List[MergeHunk]:
        """The hunks that merged cleanly, in order.

        Returns:
            List[MergeHunk]: The hunks that merged cleanly, in order.
        """
        return [hunk for hunk in self.hunks if hunk.kind == MergeHunkKind.MERGED]

    @property
    def overlaps(self) -> List[MergeHunk]:
        """The hunks where both sides overlap, in order.

        Returns:
            List[MergeHunk]: The hunks where both sides overlap, in order.
        """
        return [hunk for hunk in self.hunks if hunk.kind == MergeHunkKind.OVERLAP]

    @property
    def has_overlap(self) -> bool:
        """Whether any hunk is an overlap.

        Returns:
            bool: Whether any hunk is an overlap.
        """
        return any(hunk.kind == MergeHunkKind.OVERLAP for hunk in self.hunks)

    @property
    def engine_changes(self) -> List[MergeHunk]:
        """The hunks the engine changed, in order.

        Returns:
            List[MergeHunk]: The hunks the engine changed, in order.
        """
        return [hunk for hunk in self.hunks if hunk.is_engine_change]
