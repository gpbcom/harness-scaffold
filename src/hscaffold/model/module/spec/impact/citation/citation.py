from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.impact.citation.exception import (
    SESpecCitationInvalidIds,
    SESpecCitationInvalidKind,
    SESpecCitationInvalidLine,
    SESpecCitationInvalidPath,
    SESpecCitationInvalidTask,
)
from hscaffold.model.module.spec.impact.enums import SpecCitationKind


class SpecCitation(BaseModel):
    """One line of a file that cites asked specification IDs.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        kind (SpecCitationKind): The kind of the file.
        path (str): The path of the file, relative to the project root, with ``/``.
        line (int): The line that cites the IDs, from ``LINE_MIN``.
        ids (List[str]): The asked IDs cited on that line, in the order given.
        task (Optional[str]): The ID of the plan task, set only when ``kind`` is ``TASK``.
    """

    LINE_MIN: ClassVar[int] = 1
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    kind: SpecCitationKind = Field(description="The kind of the file.")
    path: str = Field(description="The path of the file, relative to the project root.")
    line: int = Field(description="The line that cites the IDs.")
    ids: List[str] = Field(description="The asked IDs cited on that line.")
    task: Optional[str] = Field(default=None, description="The ID of the plan task, for a task only.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> SpecCitationKind:
        """Check that ``kind`` is a citation kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SpecCitationKind: The citation kind.

        Raises:
            SESpecCitationInvalidKind: If the value is no citation kind.
        """
        if isinstance(value, SpecCitationKind):
            return value
        allowed = [kind.value for kind in SpecCitationKind]
        text: Optional[str] = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return SpecCitationKind(text)
        raise SESpecCitationInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative path inside the project and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESpecCitationInvalidPath: If the value is not a relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if (
            not text
            or "\\" in text
            or text.startswith(cls.PATH_SEPARATOR)
            or re.match(cls.DRIVE_PATTERN, text)
            or any(segment in ("", ".", "..") for segment in text.split(cls.PATH_SEPARATOR))
        ):
            raise SESpecCitationInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a relative path with forward slashes that stays inside the project.",
            )
        return text

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer from ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SESpecCitationInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SESpecCitationInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("ids", mode="before")
    def validate_ids(cls, value: JsonValue) -> List[str]:
        """Check that ``ids`` is a non-empty list of non-empty strings and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped IDs, in the order given.

        Raises:
            SESpecCitationInvalidIds: If the value is no list, is empty or holds a bad item.
        """
        if not isinstance(value, list) or not value:
            raise SESpecCitationInvalidIds(f"Invalid ids: {value!r}.", "Must be a non-empty list of IDs.")
        stripped = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(stripped):
            raise SESpecCitationInvalidIds(f"Invalid ids: {value!r}.", "Must hold only non-empty strings.")
        return stripped

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> Optional[str]:
        """Check that ``task`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped task ID, or ``None``.

        Raises:
            SESpecCitationInvalidTask: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESpecCitationInvalidTask(f"Invalid task: {value!r}.", "Must be a non-empty string.")
        return text

    @model_validator(mode="after")
    def validate_task_kind(self) -> SpecCitation:  # noqa: N804
        """Check that ``task`` is set when ``kind`` is ``TASK`` and only then.

        Returns:
            SpecCitation: The citation.

        Raises:
            SESpecCitationInvalidTask: If ``task`` does not match ``kind``.
        """
        if (self.kind == SpecCitationKind.TASK) != (self.task is not None):
            raise SESpecCitationInvalidTask(
                f"Invalid task: {self.task!r}.", "Must be set when the kind is task, and only then."
            )
        return self
