from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, Optional
from urllib.parse import urlsplit

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.reach.exception import (
    SETicketReachInvalidAddress,
    SETicketReachInvalidHint,
    SETicketReachInvalidSkill,
    SETicketReachInvalidTicket,
)


class TicketReach(BaseModel):
    """The way a person reaches a ticket from any conversation.

    Attributes:
        SKILL_PATTERN (ClassVar[str]): The kebab-case shape of a command skill's name.
        ticket (str): The ticket's ID.
        address (Optional[str]): The pull request's address.
        skill (str): The name of the command skill to call with the ID.
        hint (Optional[str]): A command the person may use.
    """

    SKILL_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"

    model_config = ConfigDict(extra="forbid", frozen=True)

    ticket: str = Field(description="The ticket's ID.")
    address: Optional[str] = Field(default=None, description="The pull request's address, an http or https URL.")
    skill: str = Field(description="The kebab-case name of the command skill to call with the ID.")
    hint: Optional[str] = Field(default=None, description="A command the person may use.")

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: Optional[JsonValue]) -> str:
        """Check that the ticket is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw ticket.

        Returns:
            str: The stripped ticket.

        Raises:
            SETicketReachInvalidTicket: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SETicketReachInvalidTicket(
                f"Invalid ticket: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("address", mode="before")
    def validate_address(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the address is ``None`` or an http or https URL with a host.

        Args:
            value (Optional[JsonValue]): The raw address.

        Returns:
            Optional[str]: The stripped address.

        Raises:
            SETicketReachInvalidAddress: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, str):
            parts = urlsplit(value.strip())
            if parts.scheme in ("http", "https") and parts.netloc:
                return value.strip()
        raise SETicketReachInvalidAddress(
            f"Invalid address: {value!r}.",
            "Must be an http or https URL.",
        )

    @field_validator("skill", mode="before")
    def validate_skill(cls, value: Optional[JsonValue]) -> str:
        """Check that the skill is a kebab-case name.

        Args:
            value (Optional[JsonValue]): The raw skill.

        Returns:
            str: The stripped skill.

        Raises:
            SETicketReachInvalidSkill: If the value is not a kebab-case name.
        """
        if not isinstance(value, str) or not fullmatch(cls.SKILL_PATTERN, value.strip()):
            raise SETicketReachInvalidSkill(
                f"Invalid skill: {value!r}.",
                "Must be a kebab-case name.",
            )
        return value.strip()

    @field_validator("hint", mode="before")
    def validate_hint(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the hint is ``None`` or a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw hint.

        Returns:
            Optional[str]: The stripped hint.

        Raises:
            SETicketReachInvalidHint: If the value is neither.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SETicketReachInvalidHint(
                f"Invalid hint: {value!r}.",
                "Must be None or a non-empty string.",
            )
        return value.strip()
