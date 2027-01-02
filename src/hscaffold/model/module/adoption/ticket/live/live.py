from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from re import fullmatch
from typing import Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CarrySource
from hscaffold.model.module.adoption.ticket.live.exception import (
    SELiveRunInvalidChanged,
    SELiveRunInvalidRun,
    SELiveRunInvalidSource,
    SELiveRunInvalidTicket,
)


class LiveRun(BaseModel):
    """One live run of a ticket in the other harness (BR-F2-09).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        ticket (str): The ticket id.
        source (CarrySource): The harness that runs it.
        run (str): The state folder or file that shows the run.
        changed (datetime): When the run state last changed, in UTC.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    ticket: str = Field(description="The ticket id.")
    source: CarrySource = Field(description="The harness that runs it.")
    run: str = Field(description="The state folder or file that shows the run.")
    changed: datetime = Field(description="When the run state last changed, in UTC.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a roadmap ticket id, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ticket id.

        Raises:
            SELiveRunInvalidTicket: If the value is refused.
        """
        if not isinstance(value, str) or not fullmatch(CarriedTicket.TICKET_PATTERN, value.strip()):
            raise SELiveRunInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a ticket id such as T1.01.")
        return value.strip()

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> CarrySource:
        """Check that ``source`` is a ``CarrySource`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CarrySource: The member.

        Raises:
            SELiveRunInvalidSource: If the value is refused.
        """
        if isinstance(value, CarrySource):
            return value
        allowed = [member.value for member in CarrySource]
        if isinstance(value, str) and value.strip() in allowed:
            return CarrySource(value.strip())
        raise SELiveRunInvalidSource(f"Invalid source: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("run", mode="before")
    def validate_run(cls, value: JsonValue) -> str:
        """Check that ``run`` is a non-empty string, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SELiveRunInvalidRun: If the value is refused.
        """
        if not isinstance(value, str) or not value.strip():
            raise SELiveRunInvalidRun(f"Invalid run: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("changed", mode="before")
    def validate_changed(cls, value: Union[JsonValue, datetime]) -> datetime:
        """Check that ``changed`` is a time zone aware date and time, and convert it to UTC.

        Args:
            value (Union[JsonValue, datetime]): The raw input.

        Returns:
            datetime: The time, in UTC.

        Raises:
            SELiveRunInvalidChanged: If the value is refused.
        """
        try:
            moment = datetime.fromisoformat(value) if isinstance(value, str) else value
            if isinstance(moment, datetime) and moment.utcoffset() is not None:
                return moment.astimezone(UTC)
        except (ValueError, OverflowError) as error:
            raise SELiveRunInvalidChanged(
                f"Invalid changed: {value!r}.", "Must be a date and time with a time zone."
            ) from error
        raise SELiveRunInvalidChanged(f"Invalid changed: {value!r}.", "Must be a date and time with a time zone.")
