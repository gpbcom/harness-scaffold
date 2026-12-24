from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.activity.ticket.exception import (
    SEActivityTicketLineInvalidClaimAgeS,
    SEActivityTicketLineInvalidIdleLeftS,
    SEActivityTicketLineInvalidLink,
    SEActivityTicketLineInvalidRoadmapId,
    SEActivityTicketLineInvalidState,
    SEActivityTicketLineInvalidTitle,
)
from hscaffold.model.module.board.view.link.link import BoardLink


class ActivityTicketLine(BaseModel):
    """One claimed ticket under a person (S-F9-01, E-F9-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        TICKET_ID_PATTERN (ClassVar[str]): The shape of a ticket id.
        CLAIM_AGE_S_MIN (ClassVar[int]): The lowest age of a claim, in seconds.
        IDLE_LEFT_S_MIN (ClassVar[int]): The lowest time left before the idle release, in seconds.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        roadmap_id (str): The roadmap id of the ticket.
        title (str): The title of the ticket.
        state (TicketState): The column of the ticket.
        claim_age_s (Optional[int]): The whole seconds since the claim.
        idle_left_s (Optional[int]): The seconds left before the idle release, ``None`` when not shown idle.
        link (BoardLink): The worktree and pull request of the ticket.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    TICKET_ID_PATTERN: ClassVar[str] = r"^T\d+\.\d+$"
    CLAIM_AGE_S_MIN: ClassVar[int] = 0
    IDLE_LEFT_S_MIN: ClassVar[int] = 0
    REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id", "title": "title", "state": "state"}

    roadmap_id: str = Field(description="The roadmap id of the ticket: T followed by its number.")
    title: str = Field(description="The title of the ticket.")
    state: TicketState = Field(description="The column of the ticket.")
    claim_age_s: Optional[int] = Field(default=None, description="The whole seconds since the claim.")
    idle_left_s: Optional[int] = Field(default=None, description="The seconds left before the idle release.")
    link: BoardLink = Field(default=BoardLink(), description="The worktree and pull request of the ticket.")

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

    @field_validator("roadmap_id", mode="before")
    def validate_roadmap_id(cls, value: JsonValue) -> str:
        """Check that ``roadmap_id`` is a ticket id.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEActivityTicketLineInvalidRoadmapId: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TICKET_ID_PATTERN, text):
            raise SEActivityTicketLineInvalidRoadmapId(
                f"Invalid roadmap_id: {value!r}.", "Must be a ticket id such as T6.12."
            )
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEActivityTicketLineInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEActivityTicketLineInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> TicketState:
        """Check that ``state`` is a ``TicketState`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            TicketState: The member.

        Raises:
            SEActivityTicketLineInvalidState: If the value is neither a ``TicketState`` nor one of its values.
        """
        if isinstance(value, TicketState):
            return value
        if isinstance(value, str) and value in {member.value for member in TicketState}:
            return TicketState(value)
        raise SEActivityTicketLineInvalidState(
            f"Invalid state: {value!r}.", f"Must be one of: {', '.join(member.value for member in TicketState)}."
        )

    @field_validator("claim_age_s", mode="before")
    def validate_claim_age_s(cls, value: JsonValue) -> Optional[int]:
        """Check that ``claim_age_s`` is ``None`` or a whole number of at least ``CLAIM_AGE_S_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The seconds, or ``None``.

        Raises:
            SEActivityTicketLineInvalidClaimAgeS: If the value is no integer, is a boolean or is below the minimum.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.CLAIM_AGE_S_MIN:
            raise SEActivityTicketLineInvalidClaimAgeS(
                f"Invalid claim_age_s: {value!r}.", f"Must be an integer of at least {cls.CLAIM_AGE_S_MIN}."
            )
        return value

    @field_validator("idle_left_s", mode="before")
    def validate_idle_left_s(cls, value: JsonValue) -> Optional[int]:
        """Check that ``idle_left_s`` is ``None`` or a whole number of at least ``IDLE_LEFT_S_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The seconds, or ``None``.

        Raises:
            SEActivityTicketLineInvalidIdleLeftS: If the value is no integer, is a boolean or is below the minimum.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.IDLE_LEFT_S_MIN:
            raise SEActivityTicketLineInvalidIdleLeftS(
                f"Invalid idle_left_s: {value!r}.", f"Must be an integer of at least {cls.IDLE_LEFT_S_MIN}."
            )
        return value

    @field_validator("link", mode="before")
    def validate_link(cls, value: JsonValue) -> BoardLink:
        """Check that ``link`` is a ``BoardLink`` or its mapping, and give ``None`` the empty link.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BoardLink: The link.

        Raises:
            SEActivityTicketLineInvalidLink: If the value is no link and no mapping.
        """
        if value is None:
            return BoardLink()
        if isinstance(value, BoardLink):
            return value
        if not isinstance(value, dict):
            raise SEActivityTicketLineInvalidLink(f"Invalid link: {value!r}.", "Must be a BoardLink or its mapping.")
        return BoardLink.model_validate(value)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def idle(self) -> bool:
        """Tell whether the claim is shown idle.

        Returns:
            bool: ``True`` when the time left before the release is shown.
        """
        return self.idle_left_s is not None
