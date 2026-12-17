from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.exception import (
    SEWorktreeInvalidBaseTree,
    SEWorktreeInvalidPath,
    SEWorktreeInvalidStartCommit,
    SEWorktreeInvalidTask,
    SEWorktreeInvalidTicket,
)


class Worktree(BaseModel):
    """One worker's worktree, beside the main checkout.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads and writes kebab-case keys.
        IDENTIFIER_PATTERN (ClassVar[str]): The pattern of an identifier.
        OBJECT_ID_PATTERN (ClassVar[str]): The pattern of a lower-cased Git object id, of 40 or 64 characters.
        ticket (str): The identifier of the ticket.
        task (str): The identifier of the task.
        path (Path): The absolute path of the worktree.
        start_commit (str): The commit the worktree started from.
        base_tree (str): The tree the worker's patch is made against.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    IDENTIFIER_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"
    OBJECT_ID_PATTERN: ClassVar[str] = r"[0-9a-f]{40}|[0-9a-f]{64}"

    ticket: str = Field(description="The identifier of the ticket.")
    task: str = Field(description="The identifier of the task.")
    path: Path = Field(description="The absolute path of the worktree.")
    start_commit: str = Field(description="The commit the worktree started from.")
    base_tree: str = Field(description="The tree the worker's patch is made against.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: Optional[JsonValue]) -> str:
        """Check that the ticket is an identifier.

        Args:
            value (Optional[JsonValue]): The raw ticket.

        Returns:
            str: The stripped identifier.

        Raises:
            SEWorktreeInvalidTicket: If the value is not an identifier.
        """
        if isinstance(value, str) and re.fullmatch(cls.IDENTIFIER_PATTERN, value.strip()):
            return value.strip()
        raise SEWorktreeInvalidTicket(
            f"Invalid ticket: {value!r}.",
            "Must be an identifier of letters, digits, dots, underscores and hyphens.",
        )

    @field_validator("task", mode="before")
    def validate_task(cls, value: Optional[JsonValue]) -> str:
        """Check that the task is an identifier.

        Args:
            value (Optional[JsonValue]): The raw task.

        Returns:
            str: The stripped identifier.

        Raises:
            SEWorktreeInvalidTask: If the value is not an identifier.
        """
        if isinstance(value, str) and re.fullmatch(cls.IDENTIFIER_PATTERN, value.strip()):
            return value.strip()
        raise SEWorktreeInvalidTask(
            f"Invalid task: {value!r}.",
            "Must be an identifier of letters, digits, dots, underscores and hyphens.",
        )

    @field_validator("path", mode="before")
    def validate_path(cls, value: Union[Path, JsonValue]) -> str:
        """Check that the path is absolute.

        Args:
            value (Union[Path, JsonValue]): The raw path, a string or a Path.

        Returns:
            str: The absolute path, which Pydantic turns into a Path in both modes.

        Raises:
            SEWorktreeInvalidPath: If the value is not an absolute path.
        """
        if isinstance(value, (str, Path)) and str(value).strip():
            path = Path(str(value).strip())
            if path.is_absolute():
                return str(path)
        raise SEWorktreeInvalidPath(
            f"Invalid path: {value!r}.",
            "Must be an absolute path.",
        )

    @field_validator("start_commit", mode="before")
    def validate_start_commit(cls, value: Optional[JsonValue]) -> str:
        """Check that the start commit is a Git object id.

        Args:
            value (Optional[JsonValue]): The raw commit.

        Returns:
            str: The lower-cased object id.

        Raises:
            SEWorktreeInvalidStartCommit: If the value is not a Git object id.
        """
        if isinstance(value, str) and re.fullmatch(cls.OBJECT_ID_PATTERN, value.strip().lower()):
            return value.strip().lower()
        raise SEWorktreeInvalidStartCommit(
            f"Invalid start-commit: {value!r}.",
            "Must be a Git object id of 40 or 64 hexadecimal characters.",
        )

    @field_validator("base_tree", mode="before")
    def validate_base_tree(cls, value: Optional[JsonValue]) -> str:
        """Check that the base tree is a Git object id.

        Args:
            value (Optional[JsonValue]): The raw tree.

        Returns:
            str: The lower-cased object id.

        Raises:
            SEWorktreeInvalidBaseTree: If the value is not a Git object id.
        """
        if isinstance(value, str) and re.fullmatch(cls.OBJECT_ID_PATTERN, value.strip().lower()):
            return value.strip().lower()
        raise SEWorktreeInvalidBaseTree(
            f"Invalid base-tree: {value!r}.",
            "Must be a Git object id of 40 or 64 hexadecimal characters.",
        )
