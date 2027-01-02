from __future__ import annotations

# Standard library imports
import re
from datetime import UTC, datetime
from typing import ClassVar, Optional, Self, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.limit.throttle.slot.exception import (
    SEThrottleSlotInvalidForced,
    SEThrottleSlotInvalidRepository,
    SEThrottleSlotInvalidRun,
    SEThrottleSlotInvalidSlotId,
    SEThrottleSlotInvalidTakenAt,
    SEThrottleSlotInvalidTask,
    SEThrottleSlotInvalidWaited,
    SEThrottleSlotInvalidWaitReason,
    SEThrottleSlotInvalidWarning,
)
from hscaffold.model.engine.orchestrator.limit.throttle.wait.enums import ThrottleWaitReason


class ThrottleSlot(BaseModel):
    """The slot an agent holds among the agents running on the machine.

    Attributes:
        SLOT_ID_PATTERN (str): The pattern of a slot id.
        WAITED_S_MIN (float): The least time an agent can have waited, in seconds.
        slot_id (Optional[str]): The hexadecimal id of the slot, or ``None`` when no slot was taken.
        repository (str): The key of the repository of the agent.
        run (Optional[str]): The run (ticket id) the agent belongs to, if any.
        task (str): The task of the agent.
        taken_at (datetime): When the slot was taken, in UTC.
        forced (bool): Whether the agent started without a slot.
        warning (Optional[str]): Why the agent started without a slot, if it did.
        waited_s (float): How long the agent waited for the throttle, in seconds.
        wait_reason (Optional[ThrottleWaitReason]): Why the agent last waited, if it did.
    """

    SLOT_ID_PATTERN: ClassVar[str] = r"[0-9a-f]+"
    WAITED_S_MIN: ClassVar[float] = 0.0

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    slot_id: Optional[str] = Field(default=None, description="The hexadecimal id of the slot, if one was taken.")
    repository: str = Field(default=None, description="The key of the repository of the agent.")  # type: ignore[assignment]
    run: Optional[str] = Field(default=None, description="The run the agent belongs to, if any.")
    task: str = Field(default=None, description="The task of the agent.")  # type: ignore[assignment]
    taken_at: datetime = Field(default=None, description="When the slot was taken, in UTC.")  # type: ignore[assignment]
    forced: bool = Field(default=False, description="Whether the agent started without a slot.")
    warning: Optional[str] = Field(default=None, description="Why the agent started without a slot.")
    waited_s: float = Field(default=0.0, description="How long the agent waited for the throttle, in seconds.")
    wait_reason: Optional[ThrottleWaitReason] = Field(default=None, description="Why the agent last waited.")

    @field_validator("slot_id", mode="before")
    def validate_slot_id(cls, value: JsonValue) -> Optional[str]:
        """Check that the slot id is absent or lower-case hexadecimal characters.

        Args:
            value (JsonValue): The raw slot id.

        Returns:
            Optional[str]: The stripped slot id, or ``None``.

        Raises:
            SEThrottleSlotInvalidSlotId: If the value is neither ``None`` nor a hexadecimal id.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.fullmatch(cls.SLOT_ID_PATTERN, value.strip()):
            raise SEThrottleSlotInvalidSlotId(
                f"Invalid slot_id: {value!r}.", "Must be lower-case hexadecimal characters."
            )
        return value.strip()

    @field_validator("repository", mode="before")
    def validate_repository(cls, value: JsonValue) -> str:
        """Check that the repository key is a non-empty string.

        Args:
            value (JsonValue): The raw text.

        Returns:
            str: The stripped text.

        Raises:
            SEThrottleSlotInvalidRepository: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEThrottleSlotInvalidRepository(f"Invalid repository: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("run", mode="before")
    def validate_run(cls, value: JsonValue) -> Optional[str]:
        """Check that the run is absent or a non-empty string.

        Args:
            value (JsonValue): The raw text.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEThrottleSlotInvalidRun: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEThrottleSlotInvalidRun(f"Invalid run: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that the task is a non-empty string.

        Args:
            value (JsonValue): The raw text.

        Returns:
            str: The stripped text.

        Raises:
            SEThrottleSlotInvalidTask: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEThrottleSlotInvalidTask(f"Invalid task: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("taken_at", mode="before")
    def validate_taken_at(cls, value: JsonValue) -> datetime:
        """Check that the time is timezone-aware, and store it in UTC.

        Args:
            value (JsonValue): The raw time, a datetime or an ISO 8601 string with an offset.

        Returns:
            datetime: The time converted to UTC.

        Raises:
            SEThrottleSlotInvalidTakenAt: If the value is not a timezone-aware time.
        """
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SEThrottleSlotInvalidTakenAt(
                    f"Invalid taken_at: {value!r}.", "Must be an ISO 8601 date and time with an offset."
                ) from error
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SEThrottleSlotInvalidTakenAt(
                f"Invalid taken_at: {value!r}.", "Must be an ISO 8601 date and time with an offset."
            )
        return parsed.astimezone(UTC)

    @field_validator("forced", mode="before")
    def validate_forced(cls, value: JsonValue) -> bool:
        """Check that ``forced`` is a boolean.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag, or ``False`` for ``None``.

        Raises:
            SEThrottleSlotInvalidForced: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEThrottleSlotInvalidForced(f"Invalid forced: {value!r}.", "Must be a boolean.")
        return value

    @field_validator("warning", mode="before")
    def validate_warning(cls, value: JsonValue) -> Optional[str]:
        """Check that the warning is absent or a non-empty string.

        Args:
            value (JsonValue): The raw text.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEThrottleSlotInvalidWarning: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEThrottleSlotInvalidWarning(f"Invalid warning: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("waited_s", mode="before")
    def validate_waited_s(cls, value: JsonValue) -> float:
        """Check that the time waited is a number of seconds that is not negative.

        Args:
            value (JsonValue): The raw number of seconds.

        Returns:
            float: The seconds, or ``0.0`` for ``None``.

        Raises:
            SEThrottleSlotInvalidWaited: If the value is neither ``None`` nor a number of at least ``WAITED_S_MIN``.
        """
        if value is None:
            return cls.WAITED_S_MIN
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not value >= cls.WAITED_S_MIN:
            raise SEThrottleSlotInvalidWaited(
                f"Invalid waited_s: {value!r}.", f"Must be a number of at least {cls.WAITED_S_MIN}."
            )
        return float(value)

    @field_validator("wait_reason", mode="before")
    def validate_wait_reason(cls, value: JsonValue) -> Optional[ThrottleWaitReason]:
        """Check that the wait reason is absent or a known reason.

        Args:
            value (JsonValue): The raw reason.

        Returns:
            Optional[ThrottleWaitReason]: The reason, or ``None``.

        Raises:
            SEThrottleSlotInvalidWaitReason: If the value is neither ``None`` nor a reason to wait.
        """
        if value is None:
            return None
        if not isinstance(value, str) or value not in [reason.value for reason in ThrottleWaitReason]:
            reasons = ", ".join(reason.value for reason in ThrottleWaitReason)
            raise SEThrottleSlotInvalidWaitReason(f"Invalid wait_reason: {value!r}.", f"Must be one of {reasons}.")
        return ThrottleWaitReason(value)

    @model_validator(mode="after")
    def validate_forced_warning(self) -> Self:  # noqa: N804
        """Check that a forced slot says why it was forced.

        Returns:
            Self: The slot.

        Raises:
            SEThrottleSlotInvalidWarning: If the slot is forced and holds no warning.
        """
        if self.forced and self.warning is None:
            raise SEThrottleSlotInvalidWarning(
                f"Invalid warning: {self.warning!r}.", "Must be given when the slot is forced."
            )
        return self
