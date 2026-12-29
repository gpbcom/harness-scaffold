from __future__ import annotations

# Standard library imports
from re import ASCII, fullmatch
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.mcp.progress.exception import (
    SETicketProgressInvalidAssumptions,
    SETicketProgressInvalidEvents,
    SETicketProgressInvalidFollowUps,
    SETicketProgressInvalidTicket,
)


class TicketProgress(BaseModel):
    """The progress of one ticket as its ``PROGRESS.md`` holds it.

    Attributes:
        TICKET_PATTERN (ClassVar[str]): The shape of a ticket ID.
        ticket (str): The ID of the ticket.
        assumptions (List[str]): The assumptions made.
        events (List[str]): The events of the ticket.
        follow_ups (List[str]): The follow-ups left.
    """

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d+$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    ticket: str = Field(description="The ID of the ticket.")
    assumptions: List[str] = Field(default_factory=list, description="The assumptions made.")
    events: List[str] = Field(default_factory=list, description="The events of the ticket.")
    follow_ups: List[str] = Field(default_factory=list, alias="follow-ups", description="The follow-ups left.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a ticket ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped ID.

        Raises:
            SETicketProgressInvalidTicket: If the value is no ticket ID.
        """
        if not isinstance(value, str) or not fullmatch(cls.TICKET_PATTERN, value.strip(), ASCII):
            raise SETicketProgressInvalidTicket(
                f"Invalid ticket: {value!r}.",  # noqa: E501
                "Must be a ticket ID such as T1.01.",
            )
        return value.strip()

    @field_validator("assumptions", mode="before")
    def validate_assumptions(cls, value: JsonValue) -> List[str]:
        """Check that ``assumptions`` is a list of non-empty strings and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped lines.

        Raises:
            SETicketProgressInvalidAssumptions: If the value is no list of non-empty strings.

        Notes:
            The message names the type only, so that no outside text reaches a log.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SETicketProgressInvalidAssumptions(
                f"Invalid assumptions: {type(value).__name__}.",  # noqa: E501
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("events", mode="before")
    def validate_events(cls, value: JsonValue) -> List[str]:
        """Check that ``events`` is a list of non-empty strings and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped lines.

        Raises:
            SETicketProgressInvalidEvents: If the value is no list of non-empty strings.

        Notes:
            The message names the type only, so that no outside text reaches a log.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SETicketProgressInvalidEvents(
                f"Invalid events: {type(value).__name__}.",  # noqa: E501
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("follow_ups", mode="before")
    def validate_follow_ups(cls, value: JsonValue) -> List[str]:
        """Check that ``follow_ups`` is a list of non-empty strings and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped lines.

        Raises:
            SETicketProgressInvalidFollowUps: If the value is no list of non-empty strings.

        Notes:
            The message names the type only, so that no outside text reaches a log.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SETicketProgressInvalidFollowUps(
                f"Invalid follow ups: {type(value).__name__}.",  # noqa: E501
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]
