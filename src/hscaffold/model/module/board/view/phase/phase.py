from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.phase.exception import (
    SEBoardPhaseBlockDuplicateTicket,
    SEBoardPhaseBlockInvalidRoadmapId,
    SEBoardPhaseBlockInvalidTickets,
    SEBoardPhaseBlockInvalidTitle,
)
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine


class BoardPhaseBlock(BaseModel):
    """One phase block of the board screen (S-F6-01).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        PHASE_ID_PATTERN (ClassVar[str]): The shape of a phase id.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        COLUMN_ORDER (ClassVar[List[TicketState]]): The order of the columns on the screen.
        roadmap_id (str): The roadmap id of the phase.
        title (str): The title of the phase.
        tickets (List[BoardTicketLine]): The tickets of the phase.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    PHASE_ID_PATTERN: ClassVar[str] = r"^P\d+$"
    REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id", "title": "title"}
    COLUMN_ORDER: ClassVar[List[TicketState]] = [
        TicketState.DONE,
        TicketState.RUNNING,
        TicketState.IN_REVIEW,
        TicketState.PLANNED,
        TicketState.READY,
        TicketState.BACKLOG,
    ]

    roadmap_id: str = Field(description="The roadmap id of the phase: P followed by its number.")
    title: str = Field(description="The title of the phase.")
    tickets: List[BoardTicketLine] = Field(default=[], description="The tickets of the phase.")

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
        """Check that ``roadmap_id`` is a phase id.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEBoardPhaseBlockInvalidRoadmapId: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.PHASE_ID_PATTERN, text):
            raise SEBoardPhaseBlockInvalidRoadmapId(f"Invalid roadmap_id: {value!r}.", "Must be a phase id such as P6.")
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEBoardPhaseBlockInvalidTitle: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardPhaseBlockInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("tickets", mode="before")
    def validate_tickets(cls, value: JsonValue) -> List[BoardTicketLine]:
        """Check that ``tickets`` is a list of ``BoardTicketLine`` or of their mappings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[BoardTicketLine]: The models.

        Raises:
            SEBoardPhaseBlockInvalidTickets: If the value is no list, or holds an item that is no model and no mapping.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (BoardTicketLine, dict)) for item in value):
            raise SEBoardPhaseBlockInvalidTickets(
                f"Invalid tickets: {value!r}.", "Must be a list of BoardTicketLine items."
            )
        return [item if isinstance(item, BoardTicketLine) else BoardTicketLine.model_validate(item) for item in value]

    @model_validator(mode="after")
    def validate_tickets_unique(self) -> BoardPhaseBlock:  # noqa: N804
        """Check that no two lines share a ticket id.

        Returns:
            BoardPhaseBlock: The model.

        Raises:
            SEBoardPhaseBlockDuplicateTicket: If two lines share a ``roadmap_id``.
        """
        identifiers = [line.roadmap_id for line in self.tickets]
        if len(identifiers) != len(set(identifiers)):
            raise SEBoardPhaseBlockDuplicateTicket(
                f"Invalid tickets of {self.roadmap_id!r}: a ticket is listed twice.", "Must list each ticket once."
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def done_count(self) -> int:
        """Count the lines that are done.

        Returns:
            int: The number of lines in ``DONE``.
        """
        return len(self.in_state(TicketState.DONE))

    @property
    def ticket_count(self) -> int:
        """Count every line.

        Returns:
            int: The number of lines.
        """
        return len(self.tickets)

    def in_state(self, state: TicketState) -> List[BoardTicketLine]:
        """List the lines of one state, in their order.

        Args:
            state (TicketState): The state.

        Returns:
            List[BoardTicketLine]: The lines in that state.
        """
        return [line for line in self.tickets if line.state == state]

    def columns(self) -> List[TicketState]:
        """List the states that hold a line, in the order of the screen.

        Returns:
            List[TicketState]: ``COLUMN_ORDER`` without the empty states.
        """
        held = {line.state for line in self.tickets}
        return [state for state in self.COLUMN_ORDER if state in held]
