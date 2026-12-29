from __future__ import annotations

# Standard library imports
import re
from datetime import date, datetime
from typing import ClassVar, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.merge.exception import (
    SEMergedTicketsInvalidAsOf,
    SEMergedTicketsInvalidTickets,
)


class MergedTickets(BaseModel):
    """The tickets merged on the development branch, and the day the schedule starts (REQ-T04-12).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        ID_PATTERN (ClassVar[str]): The shape of a ticket id, as ``T0.01``.
        DATE_PATTERN (ClassVar[str]): The shape of an ISO date, ``YYYY-MM-DD``.
        tickets (List[str]): The ids of the merged tickets, in phase and number order.
        as_of (date): The day the schedule starts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    DATE_PATTERN: ClassVar[str] = r"^\d{4}-\d{2}-\d{2}$"

    tickets: List[str] = Field(default=[], description="The ids of the merged tickets, in phase and number order.")
    as_of: date = Field(description="The day the schedule starts.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("tickets", mode="before")
    def validate_tickets(cls, value: JsonValue) -> List[str]:
        """Check that ``tickets`` is a list of distinct ticket ids, strip them and sort them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The ids in phase and number order, empty for ``None``.

        Raises:
            SEMergedTicketsInvalidTickets: If the value is no list of distinct ticket ids.
        """
        if value is None:
            return []
        entries = value if isinstance(value, list) else []
        items = [entry.strip() for entry in entries if isinstance(entry, str)]
        items = [item for item in items if re.fullmatch(cls.ID_PATTERN, item, re.ASCII)]
        if not isinstance(value, list) or len(items) != len(entries) or len(set(items)) != len(items):
            raise SEMergedTicketsInvalidTickets(
                f"Invalid tickets: {value!r}.",  # noqa: E501
                "Must be a list of distinct ticket ids, as T0.01.",
            )
        return sorted(items, key=lambda item: [int(part) for part in item[1:].split(".")])

    @field_validator("as_of", mode="before")
    def validate_as_of(cls, value: Union[JsonValue, date]) -> date:
        """Check that ``as_of`` is a date or an ISO date string.

        Args:
            value (Union[JsonValue, date]): The raw input.

        Returns:
            date: The day.

        Raises:
            SEMergedTicketsInvalidAsOf: If the value is neither.
        """
        if isinstance(value, date) and not isinstance(value, datetime):
            return value
        text = value.strip() if isinstance(value, str) else ""
        if re.fullmatch(cls.DATE_PATTERN, text, re.ASCII):
            try:
                return date.fromisoformat(text)
            except ValueError as error:
                raise SEMergedTicketsInvalidAsOf(
                    f"Invalid as_of: {value!r}.",  # noqa: E501
                    "Must be a date that exists.",
                ) from error
        raise SEMergedTicketsInvalidAsOf(
            f"Invalid as_of: {value!r}.",  # noqa: E501
            "Must be a date or a string YYYY-MM-DD.",
        )
