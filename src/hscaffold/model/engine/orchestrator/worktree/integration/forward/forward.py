from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.integration.forward.exception import (
    SEForwardedChangeInvalidDiff,
    SEForwardedChangeInvalidFile,
    SEForwardedChangeInvalidOwner,
    SEForwardedChangeInvalidTask,
    SEForwardedChangeOwnTask,
)


class ForwardedChange(BaseModel):
    """A hand-off's change to an existing file of another task.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        TASK_PATTERN (ClassVar[str]): The shape of a task identifier.
        PATH_PATTERN (ClassVar[str]): The shape of a relative posix path: no leading slash, backslash, empty or
            ``..`` part.
        task (str): The identifier of the handing task.
        owner (str): The identifier of the task that owns the file.
        file (str): The relative path of the changed file.
        diff (str): The section of the patch for that file, its ``diff --git`` header included.

    Notes:
        The change is sent to the file's owner and is never applied from the handing task's patch.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    TASK_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
    PATH_PATTERN: ClassVar[str] = r"^(?!/)(?!.*\\)(?!(.*/)?\.\.(/|$))[^/]+(/[^/]+)*$"

    task: str = Field(description="The identifier of the handing task.")
    owner: str = Field(description="The identifier of the task that owns the file.")
    file: str = Field(description="The relative path of the changed file.")
    diff: str = Field(description="The section of the patch for that file.")

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that ``task`` is an identifier and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped identifier.

        Raises:
            SEForwardedChangeInvalidTask: If the value is no task identifier.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TASK_PATTERN, text):
            raise SEForwardedChangeInvalidTask(f"Invalid task: {value!r}.", "Must be a task identifier.")
        return text

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> str:
        """Check that ``owner`` is an identifier and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped identifier.

        Raises:
            SEForwardedChangeInvalidOwner: If the value is no task identifier.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TASK_PATTERN, text):
            raise SEForwardedChangeInvalidOwner(f"Invalid owner: {value!r}.", "Must be a task identifier.")
        return text

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a relative path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEForwardedChangeInvalidFile: If the value is no relative path.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.PATH_PATTERN, text):
            raise SEForwardedChangeInvalidFile(f"Invalid file: {value!r}.", "Must be a relative path.")
        return text

    @field_validator("diff", mode="before")
    def validate_diff(cls, value: JsonValue) -> str:
        """Check that ``diff`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped patch section.

        Raises:
            SEForwardedChangeInvalidDiff: If the value is no string, or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEForwardedChangeInvalidDiff(f"Invalid diff: {value!r}.", "Must be a non-empty string.")
        return text

    @model_validator(mode="after")
    def validate_distinct_owner(self) -> ForwardedChange:  # noqa: N804
        """Check that the file's owner is not the handing task.

        Returns:
            ForwardedChange: The change itself.

        Raises:
            SEForwardedChangeOwnTask: If ``owner`` is the same task as ``task``.
        """
        if self.owner == self.task:
            raise SEForwardedChangeOwnTask(f"Invalid owner: {self.owner!r}.", "Must differ from task.")
        return self
