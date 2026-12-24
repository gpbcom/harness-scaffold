from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.activity.ticket.ticket import ActivityTicketLine
from hscaffold.model.module.board.activity.unknown.exception import (
    SEActivityUnknownLineInvalidAccount,
    SEActivityUnknownLineInvalidTicket,
)


class ActivityUnknownLine(BaseModel):
    """A claimed ticket whose holder is no active person of the team, shown ``unknown (<account>)``.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        account (str): The account that holds the claim.
        ticket (ActivityTicketLine): The claimed ticket.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    REQUIRED: ClassVar[Dict[str, str]] = {"account": "account", "ticket": "ticket"}

    account: str = Field(description="The account that holds the claim.")
    ticket: ActivityTicketLine = Field(description="The claimed ticket.")

    @model_validator(mode="before")
    def validate_required(cls, data: JsonValue) -> JsonValue:
        """Give a missing required field the value ``None``, so that its own validator refuses it.

        Args:
            data (JsonValue): The raw input.

        Returns:
            JsonValue: The input, with each missing required field set to ``None``.
        """
        if not isinstance(data, dict):
            return data
        missing = {name: None for name, alias in cls.REQUIRED.items() if name not in data and alias not in data}
        return {**missing, **data}

    @field_validator("account", mode="before")
    def validate_account(cls, value: JsonValue) -> str:
        """Check that ``account`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped account.

        Raises:
            SEActivityUnknownLineInvalidAccount: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEActivityUnknownLineInvalidAccount(f"Invalid account: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: Union[JsonValue, ActivityTicketLine]) -> ActivityTicketLine:
        """Check that ``ticket`` is an ``ActivityTicketLine`` or its mapping.

        Args:
            value (Union[JsonValue, ActivityTicketLine]): The raw input.

        Returns:
            ActivityTicketLine: The ticket line.

        Raises:
            SEActivityUnknownLineInvalidTicket: If the value is no ticket line and no mapping.
        """
        if isinstance(value, ActivityTicketLine):
            return value
        if not isinstance(value, dict):
            raise SEActivityUnknownLineInvalidTicket(
                f"Invalid ticket: {value!r}.", "Must be an ActivityTicketLine or its mapping."
            )
        return ActivityTicketLine.model_validate(value)
