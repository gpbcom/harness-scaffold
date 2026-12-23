from __future__ import annotations

# Standard library imports
from datetime import datetime
from typing import List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.exception import (
    SEAgentEvidenceInvalidBlockedBy,
    SEAgentEvidenceInvalidCallStartedAt,
    SEAgentEvidenceInvalidCallTimeoutS,
    SEAgentEvidenceInvalidFailed,
    SEAgentEvidenceInvalidLastRowAt,
    SEAgentEvidenceInvalidTaskId,
    SEAgentEvidenceInvalidTurnLimit,
    SEAgentEvidenceInvalidTurns,
)


class AgentEvidence(BaseModel):
    """What the journal says of one agent beyond its line.

    Attributes:
        task_id (str): The identifier of the agent's task.
        last_row_at (Optional[datetime]): The time of the agent's last journal row.
        call_started_at (Optional[datetime]): The start of the tool call still open.
        call_timeout_s (Optional[int]): The timeout of that call, in seconds.
        turns (Optional[int]): The turns used.
        turn_limit (Optional[int]): The agent's turn limit.
        failed (bool): Whether the agent failed.
        blocked_by (List[str]): The task ids the agent waits on.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str = Field(description="The identifier of the agent's task.")
    last_row_at: Optional[datetime] = Field(default=None, description="The time of the agent's last journal row.")
    call_started_at: Optional[datetime] = Field(default=None, description="The start of the tool call still open.")
    call_timeout_s: Optional[int] = Field(default=None, description="The timeout of that call, in seconds.")
    turns: Optional[int] = Field(default=None, description="The turns used.")
    turn_limit: Optional[int] = Field(default=None, description="The agent's turn limit.")
    failed: bool = Field(default=False, description="Whether the agent failed.")
    blocked_by: List[str] = Field(default_factory=list, description="The task ids the agent waits on.")

    @field_validator("task_id", mode="before")
    def validate_task_id(cls, value: JsonValue) -> str:
        """Check that the task id is a non-empty string.

        Args:
            value (JsonValue): The raw task id.

        Returns:
            str: The stripped task id.

        Raises:
            SEAgentEvidenceInvalidTaskId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEAgentEvidenceInvalidTaskId(f"Invalid task_id: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("last_row_at", mode="before")
    def validate_last_row_at(cls, value: Optional[Union[JsonValue, datetime]]) -> Optional[datetime]:
        """Check that the time of the last row is ``None`` or a timezone-aware datetime.

        Args:
            value (Optional[Union[JsonValue, datetime]]): The raw time of the last row.

        Returns:
            Optional[datetime]: The time of the last row.

        Raises:
            SEAgentEvidenceInvalidLastRowAt: If the value is neither.
        """
        if value is None:
            return None
        if not isinstance(value, datetime) or value.utcoffset() is None:
            raise SEAgentEvidenceInvalidLastRowAt(
                f"Invalid last_row_at: {value!r}.", "Must be None or a timezone-aware datetime."
            )
        return value

    @field_validator("call_started_at", mode="before")
    def validate_call_started_at(cls, value: Optional[Union[JsonValue, datetime]]) -> Optional[datetime]:
        """Check that the start of the call is ``None`` or a timezone-aware datetime.

        Args:
            value (Optional[Union[JsonValue, datetime]]): The raw start of the call.

        Returns:
            Optional[datetime]: The start of the call.

        Raises:
            SEAgentEvidenceInvalidCallStartedAt: If the value is neither.
        """
        if value is None:
            return None
        if not isinstance(value, datetime) or value.utcoffset() is None:
            raise SEAgentEvidenceInvalidCallStartedAt(
                f"Invalid call_started_at: {value!r}.", "Must be None or a timezone-aware datetime."
            )
        return value

    @field_validator("call_timeout_s", mode="before")
    def validate_call_timeout_s(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the timeout of the call is ``None`` or an integer of at least 1.

        Args:
            value (Optional[JsonValue]): The raw timeout of the call.

        Returns:
            Optional[int]: The timeout of the call.

        Raises:
            SEAgentEvidenceInvalidCallTimeoutS: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SEAgentEvidenceInvalidCallTimeoutS(
                f"Invalid call_timeout_s: {value!r}.", "Must be None or an integer of at least 1."
            )
        return value

    @field_validator("turns", mode="before")
    def validate_turns(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the number of turns is ``None`` or an integer of at least 0.

        Args:
            value (Optional[JsonValue]): The raw number of turns.

        Returns:
            Optional[int]: The number of turns.

        Raises:
            SEAgentEvidenceInvalidTurns: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEAgentEvidenceInvalidTurns(f"Invalid turns: {value!r}.", "Must be None or an integer of at least 0.")
        return value

    @field_validator("turn_limit", mode="before")
    def validate_turn_limit(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the turn limit is ``None`` or an integer of at least 1.

        Args:
            value (Optional[JsonValue]): The raw turn limit.

        Returns:
            Optional[int]: The turn limit.

        Raises:
            SEAgentEvidenceInvalidTurnLimit: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SEAgentEvidenceInvalidTurnLimit(
                f"Invalid turn_limit: {value!r}.", "Must be None or an integer of at least 1."
            )
        return value

    @field_validator("failed", mode="before")
    def validate_failed(cls, value: Optional[JsonValue]) -> bool:
        """Check that the failed flag is a bool.

        Args:
            value (Optional[JsonValue]): The raw flag.

        Returns:
            bool: The flag, ``False`` for ``None``.

        Raises:
            SEAgentEvidenceInvalidFailed: If the value is not a bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEAgentEvidenceInvalidFailed(f"Invalid failed: {value!r}.", "Must be a bool.")
        return value

    @field_validator("blocked_by", mode="before")
    def validate_blocked_by(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that the blocking tasks are a list of non-empty strings.

        Args:
            value (Optional[JsonValue]): The raw task ids.

        Returns:
            List[str]: The stripped task ids, empty for ``None``.

        Raises:
            SEAgentEvidenceInvalidBlockedBy: If the value is not such a list.
        """
        if value is None:
            return []
        items = value if isinstance(value, list) else [None]
        task_ids = [item.strip() for item in items if isinstance(item, str) and item.strip()]
        if len(task_ids) != len(items):
            raise SEAgentEvidenceInvalidBlockedBy(
                f"Invalid blocked_by: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return task_ids
