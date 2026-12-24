from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.ticket.exception import (
    SEBoardTicketLineInvalidAssignee,
    SEBoardTicketLineInvalidBlockedBy,
    SEBoardTicketLineInvalidLink,
    SEBoardTicketLineInvalidRoadmapId,
    SEBoardTicketLineInvalidState,
    SEBoardTicketLineInvalidTitle,
)


class BoardTicketLine(BaseModel):
    """One ticket of the board screen (S-F6-01).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        TICKET_ID_PATTERN (ClassVar[str]): The shape of a ticket id.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        roadmap_id (str): The roadmap id of the ticket.
        title (str): The title of the ticket.
        state (TicketState): The column of the ticket.
        assignee (Optional[str]): Who works on the ticket.
        blocked_by (List[str]): The ticket ids that block the ticket.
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

    TICKET_ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id", "title": "title", "state": "state"}

    roadmap_id: str = Field(description="The roadmap id of the ticket: T followed by its number.")
    title: str = Field(description="The title of the ticket.")
    state: TicketState = Field(description="The column of the ticket.")
    assignee: Optional[str] = Field(default=None, description="Who works on the ticket.")
    blocked_by: List[str] = Field(default=[], description="The ticket ids that block the ticket.")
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
            SEBoardTicketLineInvalidRoadmapId: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.TICKET_ID_PATTERN, text):
            raise SEBoardTicketLineInvalidRoadmapId(
                f"Invalid roadmap_id: {value!r}.", "Must be a ticket id such as T6.01."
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
            SEBoardTicketLineInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardTicketLineInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> TicketState:
        """Check that ``state`` is a ``TicketState`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            TicketState: The member.

        Raises:
            SEBoardTicketLineInvalidState: If the value is neither a ``TicketState`` nor one of its values.
        """
        if isinstance(value, TicketState):
            return value
        if isinstance(value, str) and value in {member.value for member in TicketState}:
            return TicketState(value)
        raise SEBoardTicketLineInvalidState(
            f"Invalid state: {value!r}.", f"Must be one of: {', '.join(member.value for member in TicketState)}."
        )

    @field_validator("assignee", mode="before")
    def validate_assignee(cls, value: JsonValue) -> Optional[str]:
        """Check that ``assignee`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEBoardTicketLineInvalidAssignee: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardTicketLineInvalidAssignee(f"Invalid assignee: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("blocked_by", mode="before")
    def validate_blocked_by(cls, value: JsonValue) -> List[str]:
        """Check that ``blocked_by`` is a list of ticket ids, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped ticket ids.

        Raises:
            SEBoardTicketLineInvalidBlockedBy: If the value is no list, or holds an item that is no ticket id.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, str) and re.fullmatch(cls.TICKET_ID_PATTERN, item.strip()) for item in value
        ):
            raise SEBoardTicketLineInvalidBlockedBy(
                f"Invalid blocked_by: {value!r}.", "Must be a list of ticket ids such as T6.01."
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("link", mode="before")
    def validate_link(cls, value: JsonValue) -> BoardLink:
        """Check that ``link`` is a ``BoardLink`` or its mapping, and give ``None`` the empty link.

        Args:
            value (JsonValue): The raw input.

        Returns:
            BoardLink: The link.

        Raises:
            SEBoardTicketLineInvalidLink: If the value is no link and no mapping.
        """
        if value is None:
            return BoardLink()
        if isinstance(value, BoardLink):
            return value
        if not isinstance(value, dict):
            raise SEBoardTicketLineInvalidLink(f"Invalid link: {value!r}.", "Must be a BoardLink or its mapping.")
        return BoardLink.model_validate(value)
