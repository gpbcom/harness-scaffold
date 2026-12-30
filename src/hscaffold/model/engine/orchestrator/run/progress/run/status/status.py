from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from hscaffold.model.engine.orchestrator.run.progress.run.status.exception import (
    SERunStatusInvalidReason,
    SERunStatusInvalidSilent,
    SERunStatusInvalidState,
    SERunStatusInvalidStopped,
    SERunStatusInvalidTicketId,
)


class RunStatus(BaseModel):
    """The state the watch gives a run.

    Attributes:
        ticket_id (str): The ticket the run works on.
        state (RunWatchState): The state of the run.
        stopped_s (float): How long the run has been stopped, in seconds.
        silent_s (Optional[float]): How long the run has written nothing, in seconds, ``None`` when not known.
        reason (Optional[str]): Why the run is in its state, ``None`` when there is nothing to say.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    ticket_id: str = Field(description="The ticket the run works on.")
    state: RunWatchState = Field(description="The state of the run.")
    stopped_s: float = Field(default=0.0, description="How long the run has been stopped, in seconds.")
    silent_s: Optional[float] = Field(
        default=None, description="How long the run has written nothing, in seconds, None when not known."
    )
    reason: Optional[str] = Field(
        default=None, description="Why the run is in its state, None when there is nothing to say."
    )

    @field_validator("ticket_id", mode="before")
    def validate_ticket_id(cls, value: Optional[JsonValue]) -> str:
        """Check that the ticket id is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw ticket id.

        Returns:
            str: The stripped ticket id.

        Raises:
            SERunStatusInvalidTicketId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERunStatusInvalidTicketId(
                f"Invalid ticket_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("state", mode="before")
    def validate_state(cls, value: Optional[JsonValue]) -> RunWatchState:
        """Check that the state is a ``RunWatchState`` or its string value.

        Args:
            value (Optional[JsonValue]): The raw state.

        Returns:
            RunWatchState: The state.

        Raises:
            SERunStatusInvalidState: If the value is not a state.
        """
        if isinstance(value, str) and value in {state.value for state in RunWatchState}:
            return RunWatchState(value)
        raise SERunStatusInvalidState(
            f"Invalid state: {value!r}.",
            f"Must be one of {', '.join(state.value for state in RunWatchState)}.",
        )

    @field_validator("stopped_s", mode="before")
    def validate_stopped_s(cls, value: Optional[JsonValue]) -> float:
        """Check that the stopped duration is ``None`` or a number of at least zero.

        Args:
            value (Optional[JsonValue]): The raw duration.

        Returns:
            float: The duration, ``0.0`` for ``None``.

        Raises:
            SERunStatusInvalidStopped: If the value is neither.
        """
        if value is None:
            return 0.0
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not value >= 0:
            raise SERunStatusInvalidStopped(
                f"Invalid stopped_s: {value!r}.",
                "Must be a number of at least 0.",
            )
        return float(value)

    @field_validator("silent_s", mode="before")
    def validate_silent_s(cls, value: Optional[JsonValue]) -> Optional[float]:
        """Check that the silent duration is ``None`` or a number of at least zero.

        Args:
            value (Optional[JsonValue]): The raw duration.

        Returns:
            Optional[float]: The duration, ``None`` when not known.

        Raises:
            SERunStatusInvalidSilent: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not value >= 0:
            raise SERunStatusInvalidSilent(
                f"Invalid silent_s: {value!r}.",
                "Must be None or a number of at least 0.",
            )
        return float(value)

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the reason is ``None`` or a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw reason.

        Returns:
            Optional[str]: The stripped reason, ``None`` when there is none.

        Raises:
            SERunStatusInvalidReason: If the value is neither.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SERunStatusInvalidReason(
                f"Invalid reason: {value!r}.",
                "Must be None or a non-empty string.",
            )
        return value.strip()

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_over(self) -> bool:
        """Tell whether the run is over.

        Returns:
            bool: ``True`` when the run ended, failed, merged or stopped.
        """
        return self.state in (RunWatchState.ENDED, RunWatchState.FAILED, RunWatchState.MERGED, RunWatchState.STOPPED)
