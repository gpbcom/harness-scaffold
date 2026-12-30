from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.orchestrator.throttle.exception import (
    SEOrchestratorThrottleConfigInvalidMaxHold,
    SEOrchestratorThrottleConfigInvalidMaxRunning,
    SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute,
    SEOrchestratorThrottleConfigInvalidStartWindow,
    SEOrchestratorThrottleConfigInvalidWaitLimit,
)


class OrchestratorThrottleConfig(HarnessSection):
    """The ``orchestrator.throttle`` section of harness.yaml, which caps the agents of the machine.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``orchestrator.throttle``.
        MAX_RUNNING_MIN (ClassVar[int]): The least value of ``max_running``.
        MAX_STARTS_PER_MINUTE_MIN (ClassVar[int]): The least value of ``max_starts_per_minute``.
        START_WINDOW_S_MIN (ClassVar[int]): The shortest window, in seconds.
        MAX_HOLD_S_MIN (ClassVar[int]): The shortest hold of a slot, in seconds.
        WAIT_LIMIT_S_MIN (ClassVar[int]): The shortest wait for a slot, in seconds.
        max_running (int): The most agents that run at once, 0 for no cap.
        max_starts_per_minute (int): The most agents started in one window, 0 for no cap.
        start_window_s (int): The window of the cap on starts, in seconds.
        max_hold_s (int): The longest an agent holds its slot, in seconds.
        wait_limit_s (int): The longest an agent waits for a slot, in seconds, before it starts anyway.
    """

    SECTION: ClassVar[str] = "orchestrator.throttle"
    MAX_RUNNING_MIN: ClassVar[int] = 0
    MAX_STARTS_PER_MINUTE_MIN: ClassVar[int] = 0
    START_WINDOW_S_MIN: ClassVar[int] = 1
    MAX_HOLD_S_MIN: ClassVar[int] = 1
    WAIT_LIMIT_S_MIN: ClassVar[int] = 1

    max_running: int = Field(default=10, description="The most agents that run at once, 0 for no cap.")
    max_starts_per_minute: int = Field(default=10, description="The most agents started in one window, 0 for no cap.")
    start_window_s: int = Field(default=60, description="The window of the cap on starts, in seconds.")
    max_hold_s: int = Field(default=7200, description="The longest an agent holds its slot, in seconds.")
    wait_limit_s: int = Field(default=1500, description="The longest an agent waits for a slot, in seconds.")

    @field_validator("max_running", mode="before")
    def validate_max_running(cls, value: JsonValue) -> JsonValue:
        """Check ``max-running``, and give ``None`` the default.

        Args:
            value (JsonValue): The raw value.

        Returns:
            JsonValue: The integer, or the default for ``None``.

        Raises:
            SEOrchestratorThrottleConfigInvalidMaxRunning: If it is not an integer in range.
        """
        if value is None:
            return cls.model_fields["max_running"].default
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.MAX_RUNNING_MIN:
            return value
        raise SEOrchestratorThrottleConfigInvalidMaxRunning(
            f"Invalid orchestrator.throttle.max-running: {value!r}.",
            f"Must be an integer of at least {cls.MAX_RUNNING_MIN}.",
        )

    @field_validator("max_starts_per_minute", mode="before")
    def validate_max_starts_per_minute(cls, value: JsonValue) -> JsonValue:
        """Check ``max-starts-per-minute``, and give ``None`` the default.

        Args:
            value (JsonValue): The raw value.

        Returns:
            JsonValue: The integer, or the default for ``None``.

        Raises:
            SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute: If it is not an integer in range.
        """
        if value is None:
            return cls.model_fields["max_starts_per_minute"].default
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.MAX_STARTS_PER_MINUTE_MIN:
            return value
        raise SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute(
            f"Invalid orchestrator.throttle.max-starts-per-minute: {value!r}.",
            f"Must be an integer of at least {cls.MAX_STARTS_PER_MINUTE_MIN}.",
        )

    @field_validator("start_window_s", mode="before")
    def validate_start_window_s(cls, value: JsonValue) -> JsonValue:
        """Check ``start-window-s``, and give ``None`` the default.

        Args:
            value (JsonValue): The raw value.

        Returns:
            JsonValue: The integer, or the default for ``None``.

        Raises:
            SEOrchestratorThrottleConfigInvalidStartWindow: If it is not an integer in range.
        """
        if value is None:
            return cls.model_fields["start_window_s"].default
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.START_WINDOW_S_MIN:
            return value
        raise SEOrchestratorThrottleConfigInvalidStartWindow(
            f"Invalid orchestrator.throttle.start-window-s: {value!r}.",
            f"Must be an integer of at least {cls.START_WINDOW_S_MIN}.",
        )

    @field_validator("max_hold_s", mode="before")
    def validate_max_hold_s(cls, value: JsonValue) -> JsonValue:
        """Check ``max-hold-s``, and give ``None`` the default.

        Args:
            value (JsonValue): The raw value.

        Returns:
            JsonValue: The integer, or the default for ``None``.

        Raises:
            SEOrchestratorThrottleConfigInvalidMaxHold: If it is not an integer in range.
        """
        if value is None:
            return cls.model_fields["max_hold_s"].default
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.MAX_HOLD_S_MIN:
            return value
        raise SEOrchestratorThrottleConfigInvalidMaxHold(
            f"Invalid orchestrator.throttle.max-hold-s: {value!r}.",
            f"Must be an integer of at least {cls.MAX_HOLD_S_MIN}.",
        )

    @field_validator("wait_limit_s", mode="before")
    def validate_wait_limit_s(cls, value: JsonValue) -> JsonValue:
        """Check ``wait-limit-s``, and give ``None`` the default.

        Args:
            value (JsonValue): The raw value.

        Returns:
            JsonValue: The integer, or the default for ``None``.

        Raises:
            SEOrchestratorThrottleConfigInvalidWaitLimit: If it is not an integer in range.
        """
        if value is None:
            return cls.model_fields["wait_limit_s"].default
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.WAIT_LIMIT_S_MIN:
            return value
        raise SEOrchestratorThrottleConfigInvalidWaitLimit(
            f"Invalid orchestrator.throttle.wait-limit-s: {value!r}.",
            f"Must be an integer of at least {cls.WAIT_LIMIT_S_MIN}.",
        )

    ############################
    # Internal Helpers Methods #
    ############################

    def _stricter_cap(self, first: int, second: int) -> int:
        """Choose the stricter of two caps, where 0 means no cap.

        Args:
            first (int): One cap.
            second (int): The other cap.

        Returns:
            int: The smallest cap that is not 0, or 0 when both are 0.

        Notes:
            - Models never log, so the choice is logged by the caller.
        """
        return min((cap for cap in (first, second) if cap), default=0)

    ############################
    # Publicly Exposed Methods #
    ############################

    def stricter(self, other: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig:
        """Combine two settings into the stricter value of each cap and window.

        Args:
            other (OrchestratorThrottleConfig): The settings of the other side.

        Returns:
            OrchestratorThrottleConfig: A new model with the smallest cap that is not 0 and the longest durations.

        Notes:
            - Both operands are left unchanged.
            - Models never log, so the result is logged by the caller.
        """
        return OrchestratorThrottleConfig.model_validate(
            {
                "max-running": self._stricter_cap(self.max_running, other.max_running),
                "max-starts-per-minute": self._stricter_cap(self.max_starts_per_minute, other.max_starts_per_minute),
                "start-window-s": max(self.start_window_s, other.start_window_s),
                "max-hold-s": max(self.max_hold_s, other.max_hold_s),
                "wait-limit-s": max(self.wait_limit_s, other.wait_limit_s),
            }
        )
