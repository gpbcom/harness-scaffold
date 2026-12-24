from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.state.entry.entry import StateEntry
from hscaffold.model.module.board.view.state.exception import (
    SEBoardStatesDuplicateTicket,
    SEBoardStatesInvalidEntries,
)


class BoardStates(BaseModel):
    """The column of each ticket of the board, in the order of the records (UC-F6-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        entries (List[StateEntry]): The column of each ticket, one entry per roadmap id.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    entries: List[StateEntry] = Field(default=[], description="The column of each ticket.")

    @field_validator("entries", mode="before")
    def validate_entries(cls, value: JsonValue) -> JsonValue:
        """Check that ``entries`` is a list of state entries or their mappings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The state entries, for Pydantic to build.

        Raises:
            SEBoardStatesInvalidEntries: If the value is no list, or holds an item that is no mapping or model.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, StateEntry)) for item in value):
            raise SEBoardStatesInvalidEntries(f"Invalid entries: {value!r}.", "Must be a list of state entries.")
        return list(value)

    @model_validator(mode="after")
    def validate_distinct(self) -> BoardStates:  # noqa: N804
        """Check that the entries have distinct roadmap ids.

        Returns:
            BoardStates: The model.

        Raises:
            SEBoardStatesDuplicateTicket: If two entries share a roadmap id.
        """
        if len({entry.roadmap_id for entry in self.entries}) != len(self.entries):
            raise SEBoardStatesDuplicateTicket(
                f"Invalid entries: {[entry.roadmap_id for entry in self.entries]!r}.",
                "Every roadmap id must appear once.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def state_of(self, roadmap_id: str) -> Optional[TicketState]:
        """Give the column of a ticket.

        Args:
            roadmap_id (str): The roadmap id of the ticket.

        Returns:
            Optional[TicketState]: The column, or ``None`` when the ticket has no entry.
        """
        return next((entry.state for entry in self.entries if entry.roadmap_id == roadmap_id), None)

    def ticket_ids(self) -> List[str]:
        """List the roadmap ids of the entries, in their order.

        Returns:
            List[str]: The roadmap ids.
        """
        return [entry.roadmap_id for entry in self.entries]
