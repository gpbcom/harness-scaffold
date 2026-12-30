from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.limit.throttle.state.exception import (
    SEThrottleStateInvalidHoldMetBy,
    SEThrottleStateInvalidHoldUntil,
    SEThrottleStateInvalidMaxRunning,
    SEThrottleStateInvalidMaxStarts,
    SEThrottleStateInvalidRunning,
    SEThrottleStateInvalidStarts,
    SEThrottleStateInvalidWaits,
    SEThrottleStateInvalidWarnings,
    SEThrottleStateInvalidWindow,
)
from hscaffold.model.engine.orchestrator.limit.throttle.wait.wait import ThrottleWait


class ThrottleState(BaseModel):
    """The figures of the machine throttle at one moment.

    Attributes:
        RUNNING_MIN (int): The least number of agents running.
        MAX_RUNNING_MIN (int): The least cap of agents running, which means no cap.
        STARTS_MIN (int): The least number of starts.
        MAX_STARTS_MIN (int): The least cap of starts, which means no cap.
        WINDOW_S_MIN (int): The least length of the window, in seconds.
        running (int): The agents holding a slot on the machine.
        max_running (int): The cap of agents running, ``0`` for no cap.
        starts (int): The starts in the window.
        max_starts (int): The cap of starts in the window, ``0`` for no cap.
        window_s (int): The length of the window, in seconds.
        hold_until (Optional[datetime]): The end of the hold after a rate limit, in UTC.
        hold_met_by (Optional[str]): The task that met the rate limit.
        waits (List[ThrottleWait]): The agents waiting.
        warnings (List[str]): What the throttle could not do.
    """

    RUNNING_MIN: ClassVar[int] = 0
    MAX_RUNNING_MIN: ClassVar[int] = 0
    STARTS_MIN: ClassVar[int] = 0
    MAX_STARTS_MIN: ClassVar[int] = 0
    WINDOW_S_MIN: ClassVar[int] = 1

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    running: int = Field(default=None, description="The agents holding a slot on the machine.")  # type: ignore[assignment]
    max_running: int = Field(default=None, description="The cap of agents running, 0 for no cap.")  # type: ignore[assignment]
    starts: int = Field(default=None, description="The starts in the window.")  # type: ignore[assignment]
    max_starts: int = Field(default=None, description="The cap of starts in the window, 0 for no cap.")  # type: ignore[assignment]
    window_s: int = Field(default=None, description="The length of the window, in seconds.")  # type: ignore[assignment]
    hold_until: Optional[datetime] = Field(default=None, description="The end of the hold after a rate limit, in UTC.")
    hold_met_by: Optional[str] = Field(default=None, description="The task that met the rate limit.")
    waits: List[ThrottleWait] = Field(default_factory=list, description="The agents waiting.")
    warnings: List[str] = Field(default_factory=list, description="What the throttle could not do.")

    @field_validator("running", mode="before")
    def validate_running(cls, value: JsonValue) -> int:
        """Check that ``running`` is an integer of at least its minimum.

        Args:
            value (JsonValue): The raw figure.

        Returns:
            int: The figure.

        Raises:
            SEThrottleStateInvalidRunning: If the value is not an integer of at least the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.RUNNING_MIN:
            raise SEThrottleStateInvalidRunning(
                f"Invalid running: {value!r}.", f"Must be an integer of at least {cls.RUNNING_MIN}."
            )
        return value

    @field_validator("max_running", mode="before")
    def validate_max_running(cls, value: JsonValue) -> int:
        """Check that ``max_running`` is an integer of at least its minimum.

        Args:
            value (JsonValue): The raw figure.

        Returns:
            int: The figure.

        Raises:
            SEThrottleStateInvalidMaxRunning: If the value is not an integer of at least the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.MAX_RUNNING_MIN:
            raise SEThrottleStateInvalidMaxRunning(
                f"Invalid max_running: {value!r}.", f"Must be an integer of at least {cls.MAX_RUNNING_MIN}."
            )
        return value

    @field_validator("starts", mode="before")
    def validate_starts(cls, value: JsonValue) -> int:
        """Check that ``starts`` is an integer of at least its minimum.

        Args:
            value (JsonValue): The raw figure.

        Returns:
            int: The figure.

        Raises:
            SEThrottleStateInvalidStarts: If the value is not an integer of at least the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.STARTS_MIN:
            raise SEThrottleStateInvalidStarts(
                f"Invalid starts: {value!r}.", f"Must be an integer of at least {cls.STARTS_MIN}."
            )
        return value

    @field_validator("max_starts", mode="before")
    def validate_max_starts(cls, value: JsonValue) -> int:
        """Check that ``max_starts`` is an integer of at least its minimum.

        Args:
            value (JsonValue): The raw figure.

        Returns:
            int: The figure.

        Raises:
            SEThrottleStateInvalidMaxStarts: If the value is not an integer of at least the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.MAX_STARTS_MIN:
            raise SEThrottleStateInvalidMaxStarts(
                f"Invalid max_starts: {value!r}.", f"Must be an integer of at least {cls.MAX_STARTS_MIN}."
            )
        return value

    @field_validator("window_s", mode="before")
    def validate_window_s(cls, value: JsonValue) -> int:
        """Check that ``window_s`` is an integer of at least its minimum.

        Args:
            value (JsonValue): The raw figure.

        Returns:
            int: The figure.

        Raises:
            SEThrottleStateInvalidWindow: If the value is not an integer of at least the minimum.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.WINDOW_S_MIN:
            raise SEThrottleStateInvalidWindow(
                f"Invalid window_s: {value!r}.", f"Must be an integer of at least {cls.WINDOW_S_MIN}."
            )
        return value

    @field_validator("hold_until", mode="before")
    def validate_hold_until(cls, value: JsonValue) -> Optional[datetime]:
        """Check that the time is absent or timezone-aware, and store it in UTC.

        Args:
            value (JsonValue): The raw time, a datetime or an ISO 8601 string with an offset.

        Returns:
            Optional[datetime]: The time converted to UTC, or ``None``.

        Raises:
            SEThrottleStateInvalidHoldUntil: If the value is not a timezone-aware time.
        """
        if value is None:
            return None
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError as error:
                raise SEThrottleStateInvalidHoldUntil(
                    f"Invalid hold_until: {value!r}.", "Must be an ISO 8601 date and time with an offset."
                ) from error
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SEThrottleStateInvalidHoldUntil(
                f"Invalid hold_until: {value!r}.", "Must be an ISO 8601 date and time with an offset."
            )
        return parsed.astimezone(UTC)

    @field_validator("hold_met_by", mode="before")
    def validate_hold_met_by(cls, value: JsonValue) -> Optional[str]:
        """Check that the task that met the rate limit is absent or a non-empty string.

        Args:
            value (JsonValue): The raw text.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEThrottleStateInvalidHoldMetBy: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEThrottleStateInvalidHoldMetBy(f"Invalid hold_met_by: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("waits", mode="before")
    def validate_waits(cls, value: JsonValue) -> List[ThrottleWait]:
        """Check that the waits are a list of ``ThrottleWait`` or mappings of one.

        Args:
            value (JsonValue): The raw waits.

        Returns:
            List[ThrottleWait]: The waits, empty for ``None``.

        Raises:
            SEThrottleStateInvalidWaits: If the value is not a list of waits or mappings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (ThrottleWait, dict)) for item in value):
            raise SEThrottleStateInvalidWaits(
                f"Invalid waits: {value!r}.", "Must be a list of throttle waits or mappings of one."
            )
        return [ThrottleWait.model_validate(item) for item in value]

    @field_validator("warnings", mode="before")
    def validate_warnings(cls, value: JsonValue) -> List[str]:
        """Check that the warnings are a list of non-empty strings.

        Args:
            value (JsonValue): The raw warnings.

        Returns:
            List[str]: The stripped warnings, empty for ``None``.

        Raises:
            SEThrottleStateInvalidWarnings: If the value is not a list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEThrottleStateInvalidWarnings(
                f"Invalid warnings: {value!r}.", "Must be a list of non-empty strings."
            )
        return [item.strip() for item in value if isinstance(item, str)]

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self) -> List[str]:
        """Format the figures, the hold, the waits and the warnings, one sentence per line.

        Returns:
            List[str]: The figures, then the hold if any, the waits by ``since`` and the warnings.
        """
        max_running = self.max_running or "no cap"
        max_starts = self.max_starts or "no cap"
        figures = f"Agents running: {self.running} of {max_running}."
        starts = f"Starts in the last {self.window_s} s: {self.starts} of {max_starts}."
        lines = [f"{figures} {starts}"]
        if self.hold_until is not None:
            met_by = self.hold_met_by or "an agent"
            lines.append(f"Held until {self.hold_until:%H:%M:%S} UTC after a rate limit met by {met_by}.")
        lines.extend(wait.summary for wait in sorted(self.waits, key=lambda wait: wait.since))
        lines.extend(self.warnings)
        return lines
