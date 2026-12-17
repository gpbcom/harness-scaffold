from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional, Tuple

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.column.mapping.exception import (
    SEColumnMappingInvalidBacklog,
    SEColumnMappingInvalidDone,
    SEColumnMappingInvalidInReview,
    SEColumnMappingInvalidPlanned,
    SEColumnMappingInvalidReady,
    SEColumnMappingInvalidRunning,
)
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.model import PmModel


class ColumnMapping(PmModel):
    """The column of each ticket state.

    Attributes:
        STATES (Tuple[TicketState, ...]): The ticket states, in board order.
        backlog (str): The column of the backlog state.
        ready (str): The column of the ready state.
        planned (str): The column of the planned state.
        running (str): The column of the running state.
        in_review (str): The column of the in-review state.
        done (str): The column of the done state.
    """

    STATES: ClassVar[Tuple[TicketState, ...]] = (
        TicketState.BACKLOG,
        TicketState.READY,
        TicketState.PLANNED,
        TicketState.RUNNING,
        TicketState.IN_REVIEW,
        TicketState.DONE,
    )

    backlog: str = Field(description="The column of the backlog state.")
    ready: str = Field(description="The column of the ready state.")
    planned: str = Field(description="The column of the planned state.")
    running: str = Field(description="The column of the running state.")
    in_review: str = Field(description="The column of the in-review state.")
    done: str = Field(description="The column of the done state.")

    @field_validator("backlog", mode="before")
    def validate_backlog(cls, value: JsonValue) -> str:
        """Check that the backlog is a non-empty string.

        Args:
            value (JsonValue): The raw backlog.

        Returns:
            str: The stripped backlog.

        Raises:
            SEColumnMappingInvalidBacklog: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEColumnMappingInvalidBacklog(
                f"Invalid backlog: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("ready", mode="before")
    def validate_ready(cls, value: JsonValue) -> str:
        """Check that the ready is a non-empty string.

        Args:
            value (JsonValue): The raw ready.

        Returns:
            str: The stripped ready.

        Raises:
            SEColumnMappingInvalidReady: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEColumnMappingInvalidReady(
                f"Invalid ready: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("planned", mode="before")
    def validate_planned(cls, value: JsonValue) -> str:
        """Check that the planned is a non-empty string.

        Args:
            value (JsonValue): The raw planned.

        Returns:
            str: The stripped planned.

        Raises:
            SEColumnMappingInvalidPlanned: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEColumnMappingInvalidPlanned(
                f"Invalid planned: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("running", mode="before")
    def validate_running(cls, value: JsonValue) -> str:
        """Check that the running is a non-empty string.

        Args:
            value (JsonValue): The raw running.

        Returns:
            str: The stripped running.

        Raises:
            SEColumnMappingInvalidRunning: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEColumnMappingInvalidRunning(
                f"Invalid running: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("in_review", mode="before")
    def validate_in_review(cls, value: JsonValue) -> str:
        """Check that the in review is a non-empty string.

        Args:
            value (JsonValue): The raw in review.

        Returns:
            str: The stripped in review.

        Raises:
            SEColumnMappingInvalidInReview: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEColumnMappingInvalidInReview(
                f"Invalid in review: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("done", mode="before")
    def validate_done(cls, value: JsonValue) -> str:
        """Check that the done is a non-empty string.

        Args:
            value (JsonValue): The raw done.

        Returns:
            str: The stripped done.

        Raises:
            SEColumnMappingInvalidDone: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEColumnMappingInvalidDone(
                f"Invalid done: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    def column_for(self, state: TicketState) -> str:
        """Return the column of a state.

        Args:
            state (TicketState): The state.

        Returns:
            str: The column mapped to the state.
        """
        return str(getattr(self, state.name.lower()))

    def state_of(self, column: str) -> Optional[TicketState]:
        """Return the first state whose column is the given one.

        Args:
            column (str): The column.

        Returns:
            Optional[TicketState]: The state, or ``None`` when no state maps to the column.
        """
        for state in self.STATES:
            if self.column_for(state) == column:
                return state
        return None
