from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.plan.holding.exception import (
    SETicketHoldingInvalidFiles,
    SETicketHoldingInvalidTicket,
)


class TicketHolding(BaseModel):
    """The files one other open ticket holds that a ticket also needs (UC-F5-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        ticket (str): The name of the folder of the other ticket.
        files (List[str]): The files it holds.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    ticket: str = Field(description="The name of the folder of the other ticket.")
    files: List[str] = Field(default=[], description="The files the ticket holds.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SETicketHoldingInvalidTicket: If the value is no non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SETicketHoldingInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("files", mode="before")
    def validate_files(cls, value: JsonValue) -> List[str]:
        """Check that ``files`` is a list of non-empty strings, strip them, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SETicketHoldingInvalidFiles: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SETicketHoldingInvalidFiles(
                f"Invalid files: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]
