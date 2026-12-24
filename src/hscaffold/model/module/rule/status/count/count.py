from __future__ import annotations

# Standard library imports
from typing import ClassVar, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.rule.status.count.exception import (
    SETicketStateCountInvalidCount,
    SETicketStateCountInvalidState,
)


class TicketStateCount(BaseModel):
    """The number of tickets in one state of the board.

    Attributes:
        COUNT_MIN (ClassVar[int]): The smallest count.
        state (TicketState): The state.
        count (int): The number of tickets in it, from ``COUNT_MIN``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    COUNT_MIN: ClassVar[int] = 0

    state: TicketState = Field(description="The state of the board.")
    count: int = Field(description="The number of tickets in the state.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("state", mode="before")
    def validate_state(cls, value: Union[JsonValue, TicketState]) -> TicketState:
        """Check that ``state`` is a member of ``TicketState`` or its exact value.

        Args:
            value (Union[JsonValue, TicketState]): The raw input.

        Returns:
            TicketState: The member.

        Raises:
            SETicketStateCountInvalidState: If the value is no member.
        """
        allowed = [member.value for member in TicketState]
        if isinstance(value, str) and value in allowed:
            return TicketState(value)
        raise SETicketStateCountInvalidState(f"Invalid state: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("count", mode="before")
    def validate_count(cls, value: JsonValue) -> int:
        """Check that ``count`` is an integer from ``COUNT_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SETicketStateCountInvalidCount: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.COUNT_MIN:
            raise SETicketStateCountInvalidCount(
                f"Invalid count: {value!r}.", f"Must be an integer of at least {cls.COUNT_MIN}."
            )
        return value
