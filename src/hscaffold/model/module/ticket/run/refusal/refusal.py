from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.integration.result.result import IntegrationResult
from hscaffold.model.module.ticket.run.refusal.exception import (
    SEHandoffRefusalInvalidFiles,
    SEHandoffRefusalInvalidTask,
)


class HandoffRefusal(BaseModel):
    """The files of one task whose hand-off was refused at integration.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        IDENTIFIER_PATTERN (ClassVar[str]): The shape of a task identifier.
        PATH_PATTERN (ClassVar[str]): The shape of a relative posix path, the one of ``IntegrationResult``.
        task (str): The identifier of the refused task.
        files (List[str]): The relative paths that had the hand-off refused.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    IDENTIFIER_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"
    PATH_PATTERN: ClassVar[str] = IntegrationResult.PATH_PATTERN

    task: str = Field(description="The identifier of the refused task.")
    files: List[str] = Field(description="The relative paths that had the hand-off refused.")

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that ``task`` is a task identifier and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped identifier.

        Raises:
            SEHandoffRefusalInvalidTask: If the value is no task identifier.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.IDENTIFIER_PATTERN, text):
            raise SEHandoffRefusalInvalidTask(f"Invalid task: {value!r}.", "Must be a task identifier.")
        return text

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` is a non-empty list of relative paths and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SEHandoffRefusalInvalidFiles: If the value is no non-empty list of relative paths.
        """
        items = [item.strip() if isinstance(item, str) else "" for item in value] if isinstance(value, list) else []
        if not items or any(not re.fullmatch(cls.PATH_PATTERN, item) for item in items):
            raise SEHandoffRefusalInvalidFiles(
                f"Invalid files: {value!r}.", "Must be a non-empty list of relative paths."
            )
        return items
