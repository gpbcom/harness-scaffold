from __future__ import annotations

# Standard library imports
import re
from datetime import UTC, datetime
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.refusal.enums import GitAction
from hscaffold.model.engine.orchestrator.worktree.refusal.exception import (
    SEGitRefusalInvalidAction,
    SEGitRefusalInvalidAt,
    SEGitRefusalInvalidTask,
)


class GitRefusal(BaseModel):
    """The event recorded when the engine refuses a Git action that only a person may take.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads and writes kebab-case keys.
        IDENTIFIER_PATTERN (ClassVar[str]): The pattern of an identifier.
        task (str): The identifier of the task that asked for the action.
        action (GitAction): The refused action.
        at (datetime): When the action was refused, in UTC.

    Notes:
        - **It never holds the command line.**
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

    task: str = Field(description="The identifier of the task that asked for the action.")
    action: GitAction = Field(description="The refused action.")
    at: datetime = Field(description="When the action was refused, in UTC.")

    @field_validator("task", mode="before")
    def validate_task(cls, value: Optional[JsonValue]) -> str:
        """Check that the task is an identifier.

        Args:
            value (Optional[JsonValue]): The raw task.

        Returns:
            str: The stripped identifier.

        Raises:
            SEGitRefusalInvalidTask: If the value is not an identifier.
        """
        if isinstance(value, str) and re.fullmatch(cls.IDENTIFIER_PATTERN, value.strip()):
            return value.strip()
        raise SEGitRefusalInvalidTask(
            f"Invalid task: {value!r}.",
            "Must be an identifier of letters, digits, dots, underscores and hyphens.",
        )

    @field_validator("action", mode="before")
    def validate_action(cls, value: Union[GitAction, JsonValue]) -> GitAction:
        """Check that the action is a GitAction or its value.

        Args:
            value (Union[GitAction, JsonValue]): The raw action.

        Returns:
            GitAction: The action.

        Raises:
            SEGitRefusalInvalidAction: If the value is not a GitAction or its value.
        """
        if isinstance(value, GitAction):
            return value
        if isinstance(value, str) and value in {action.value for action in GitAction}:
            return GitAction(value)
        raise SEGitRefusalInvalidAction(
            f"Invalid action: {value!r}.",
            f"Must be one of {', '.join(action.value for action in GitAction)}.",
        )

    @field_validator("at", mode="before")
    def validate_at(cls, value: Union[datetime, JsonValue]) -> datetime:
        """Check that the moment is timezone-aware, and convert it to UTC.

        Args:
            value (Union[datetime, JsonValue]): The raw moment, a datetime or an ISO 8601 string.

        Returns:
            datetime: The moment in UTC.

        Raises:
            SEGitRefusalInvalidAt: If the value is not a timezone-aware datetime or ISO 8601 string.
        """
        moment: Optional[datetime] = None
        if isinstance(value, datetime):
            moment = value
        elif isinstance(value, str):
            try:
                moment = datetime.fromisoformat(value.strip())
            except ValueError:
                moment = None
        if moment is None or moment.utcoffset() is None:
            raise SEGitRefusalInvalidAt(
                f"Invalid at: {value!r}.",
                "Must be a datetime or an ISO 8601 string with a UTC offset.",
            )
        return moment.astimezone(UTC)
