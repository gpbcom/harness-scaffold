from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.efficiency.phase.exception import (
    SEPhaseFactsDuplicateTicket,
    SEPhaseFactsInvalidHostAvailable,
    SEPhaseFactsInvalidPhase,
    SEPhaseFactsInvalidTickets,
)
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts


class PhaseFacts(BaseModel):
    """The facts of one phase that its efficiency report is written from.

    Attributes:
        PHASE_PATTERN (ClassVar[str]): The pattern of a phase id.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        phase (str): The phase id.
        tickets (List[TicketFacts]): The facts of each ticket of the phase.
        host_available (bool): Whether the host (GitHub) could be asked.
    """

    PHASE_PATTERN: ClassVar[str] = r"^P\d+$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    phase: str = Field(description="The phase id.")
    tickets: List[TicketFacts] = Field(description="The facts of each ticket of the phase.")
    host_available: bool = Field(default=False, description="Whether the host could be asked.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("phase", mode="before")
    def validate_phase(cls, value: JsonValue) -> str:
        """Check that ``phase`` is a phase id and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEPhaseFactsInvalidPhase: If the value is no phase id.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.PHASE_PATTERN[1:-1], text):
            raise SEPhaseFactsInvalidPhase(f"Invalid phase: {value!r}.", "Must look like P5.")
        return text

    @field_validator("tickets", mode="before")
    def validate_tickets(cls, value: JsonValue) -> List[JsonValue]:
        """Check that ``tickets`` is a list of ticket facts or mappings with no ticket twice.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[JsonValue]: The entries, to be built by the model.

        Raises:
            SEPhaseFactsInvalidTickets: If the value is no list or an entry is neither facts nor a mapping.
            SEPhaseFactsDuplicateTicket: If two entries name the same ticket.
        """
        if not isinstance(value, list) or any(not isinstance(item, (dict, TicketFacts)) for item in value):
            raise SEPhaseFactsInvalidTickets(f"Invalid tickets: {value!r}.", "Must be a list of ticket facts.")
        seen: List[Union[str, JsonValue]] = []
        for item in value:
            if isinstance(item, TicketFacts):
                ticket: JsonValue = item.ticket
            elif isinstance(item, dict):
                raw = item.get("ticket")
                ticket = raw.strip() if isinstance(raw, str) else raw
            else:
                continue
            if ticket in seen:
                raise SEPhaseFactsDuplicateTicket(f"Duplicate ticket: {ticket!r}.", "List each ticket once.")
            seen.append(ticket)
        return list(value)

    @field_validator("host_available", mode="before")
    def validate_host_available(cls, value: JsonValue) -> bool:
        """Check that ``host_available`` is a real boolean, ``None`` giving False.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEPhaseFactsInvalidHostAvailable: If the value is no boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEPhaseFactsInvalidHostAvailable(f"Invalid host-available: {value!r}.", "Must be a boolean.")
        return value
