from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.view.state.entry.exception import (
    SEStateEntryInvalidRoadmapId,
    SEStateEntryInvalidState,
)


class StateEntry(BaseModel):
    """The column of one ticket of the board (UC-F6-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        roadmap_id (str): The roadmap id of the ticket.
        state (TicketState): The column the ticket is in.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id", "state": "state"}

    roadmap_id: str = Field(description="The roadmap id of the ticket: P, E or T followed by its number.")
    state: TicketState = Field(description="The column the ticket is in.")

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
        """Check that ``roadmap_id`` is a phase, epic or ticket id.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEStateEntryInvalidRoadmapId: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(BoardRecord.ROADMAP_ID_PATTERN, text):
            raise SEStateEntryInvalidRoadmapId(
                f"Invalid roadmap_id: {value!r}.", "Must be a phase, epic or ticket id such as P6, E6.1 or T6.01."
            )
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> TicketState:
        """Check that ``state`` is a ``TicketState`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            TicketState: The member.

        Raises:
            SEStateEntryInvalidState: If the value is neither a ``TicketState`` nor one of its values.
        """
        if isinstance(value, TicketState):
            return value
        if isinstance(value, str) and value in {member.value for member in TicketState}:
            return TicketState(value)
        raise SEStateEntryInvalidState(
            f"Invalid state: {value!r}.", f"Must be one of: {', '.join(member.value for member in TicketState)}."
        )
