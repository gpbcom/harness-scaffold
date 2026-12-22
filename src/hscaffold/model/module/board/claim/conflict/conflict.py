from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.claim.conflict.exception import (
    SEClaimConflictInvalidHolderAccount,
    SEClaimConflictInvalidHolderName,
    SEClaimConflictInvalidIdleDays,
    SEClaimConflictInvalidTicket,
    SEClaimConflictInvalidTitle,
)


class ClaimConflict(BaseModel):
    """What the claim conflict screen shows (S-F9-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        TICKET_PATTERN (ClassVar[str]): The shape of a roadmap ticket id.
        REQUIRED (ClassVar[List[str]]): The fields that have no default.
        ticket (str): The roadmap id of the ticket.
        title (str): The title of the ticket.
        holder_id (Optional[str]): The person id of the holder, or ``None`` when the holder is in no person.
        holder_name (str): The name of the person, or the display name of the tool account.
        holder_account (str): The id of the holder's tool account.
        since (Optional[AwareDatetime]): When the holder took the ticket.
        state (Optional[str]): The state of the ticket in the tool, shown as ``unknown`` when ``None``.
        pull_request (Optional[str]): The pull request of the ticket.
        last_activity_at (Optional[AwareDatetime]): When the holder last showed activity.
        idle_days (int): The days without activity, where 0 means never released.
        can_take_over (bool): Whether the person may take the ticket over.
        ready (List[str]): The ticket ids to suggest.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d+$"
    REQUIRED: ClassVar[List[str]] = ["ticket", "title", "holder_name", "holder_account", "idle_days"]

    ticket: str = Field(description="The roadmap id of the ticket.")
    title: str = Field(description="The title of the ticket.")
    holder_id: Optional[str] = Field(default=None, description="The person id of the holder, if any.")
    holder_name: str = Field(description="The name of the person, or the display name of the tool account.")
    holder_account: str = Field(description="The id of the holder's tool account.")
    since: Optional[AwareDatetime] = Field(default=None, description="When the holder took the ticket.")
    state: Optional[str] = Field(default=None, description="The state of the ticket in the tool.")
    pull_request: Optional[str] = Field(default=None, description="The pull request of the ticket.")
    last_activity_at: Optional[AwareDatetime] = Field(default=None, description="When the holder last showed activity.")
    idle_days: int = Field(description="The days without activity, where 0 means never released.")
    can_take_over: bool = Field(default=False, description="Whether the person may take the ticket over.")
    ready: List[str] = Field(default=[], description="The ticket ids to suggest.")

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
        missing = {name: None for name in cls.REQUIRED if name not in data}
        return {**missing, **data}

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> str:
        """Check that ``ticket`` is a roadmap ticket id.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEClaimConflictInvalidTicket: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TICKET_PATTERN, text):
            raise SEClaimConflictInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a ticket id such as T6.09.")
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped title.

        Raises:
            SEClaimConflictInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEClaimConflictInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("holder_name", mode="before")
    def validate_holder_name(cls, value: JsonValue) -> str:
        """Check that ``holder_name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEClaimConflictInvalidHolderName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEClaimConflictInvalidHolderName(f"Invalid holder_name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("holder_account", mode="before")
    def validate_holder_account(cls, value: JsonValue) -> str:
        """Check that ``holder_account`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped account id.

        Raises:
            SEClaimConflictInvalidHolderAccount: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEClaimConflictInvalidHolderAccount(
                f"Invalid holder_account: {value!r}.", "Must be a non-empty string."
            )
        return text

    @field_validator("idle_days", mode="before")
    def validate_idle_days(cls, value: JsonValue) -> int:
        """Check that ``idle_days`` is an integer of at least 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The days.

        Raises:
            SEClaimConflictInvalidIdleDays: If the value is no integer, is a bool or is negative.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEClaimConflictInvalidIdleDays(f"Invalid idle_days: {value!r}.", "Must be an integer of 0 or more.")
        return value

    @field_validator("can_take_over", mode="before")
    def validate_can_take_over(cls, value: JsonValue) -> JsonValue:
        """Give ``None`` the default ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The value, or ``False`` for ``None``.
        """
        return False if value is None else value

    @field_validator("ready", mode="before")
    def validate_ready(cls, value: JsonValue) -> JsonValue:
        """Give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The value, or the empty list for ``None``.
        """
        return [] if value is None else value
