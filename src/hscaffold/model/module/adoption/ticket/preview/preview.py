from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.live.live import LiveRun
from hscaffold.model.module.adoption.ticket.preview.exception import (
    SECarryPreviewDuplicateTicket,
    SECarryPreviewInvalidCardsChecked,
    SECarryPreviewInvalidLiveRuns,
    SECarryPreviewInvalidPullRequestsChecked,
    SECarryPreviewInvalidTickets,
)


class CarryPreview(BaseModel):
    """What the preview of a carry-over shows (UC-F2-10).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and validates the defaults.
        tickets (List[CarriedTicket]): The open tickets, one entry per ticket.
        live_runs (List[LiveRun]): The live runs found.
        cards_checked (bool): Whether the board cards were checked.
        pull_requests_checked (bool): Whether the pull requests were checked.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    tickets: List[CarriedTicket] = Field(default=[], description="The open tickets, one entry per ticket.")
    live_runs: List[LiveRun] = Field(default=[], description="The live runs found.")
    cards_checked: bool = Field(default=False, description="Whether the board cards were checked.")
    pull_requests_checked: bool = Field(default=False, description="Whether the pull requests were checked.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("tickets", mode="before")
    def validate_tickets(cls, value: JsonValue) -> JsonValue:
        """Check that ``tickets`` is a list of carried tickets, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SECarryPreviewInvalidTickets: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(entry, (CarriedTicket, dict)) for entry in value):
            raise SECarryPreviewInvalidTickets(f"Invalid tickets: {value!r}.", "Must be a list of carried tickets.")
        return list(value)

    @field_validator("live_runs", mode="before")
    def validate_live_runs(cls, value: JsonValue) -> JsonValue:
        """Check that ``live_runs`` is a list of live runs, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SECarryPreviewInvalidLiveRuns: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(entry, (LiveRun, dict)) for entry in value):
            raise SECarryPreviewInvalidLiveRuns(f"Invalid live_runs: {value!r}.", "Must be a list of live runs.")
        return list(value)

    @field_validator("cards_checked", mode="before")
    def validate_cards_checked(cls, value: JsonValue) -> bool:
        """Check that ``cards_checked`` is a boolean, and turn ``None`` into False.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag, False for None.

        Raises:
            SECarryPreviewInvalidCardsChecked: If the value is refused.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SECarryPreviewInvalidCardsChecked(f"Invalid cards_checked: {value!r}.", "Must be a boolean.")
        return value

    @field_validator("pull_requests_checked", mode="before")
    def validate_pull_requests_checked(cls, value: JsonValue) -> bool:
        """Check that ``pull_requests_checked`` is a boolean, and turn ``None`` into False.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag, False for None.

        Raises:
            SECarryPreviewInvalidPullRequestsChecked: If the value is refused.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SECarryPreviewInvalidPullRequestsChecked(
                f"Invalid pull_requests_checked: {value!r}.", "Must be a boolean."
            )
        return value

    @model_validator(mode="after")
    def validate_unique_tickets(self) -> CarryPreview:  # noqa: N804
        """Check that no two entries are for one ticket.

        Returns:
            CarryPreview: The preview.

        Raises:
            SECarryPreviewDuplicateTicket: If a ticket id appears twice.
        """
        ids = [entry.ticket for entry in self.tickets]
        if len(set(ids)) != len(ids):
            raise SECarryPreviewDuplicateTicket(f"Invalid tickets: {ids!r}.", "Must be one entry per ticket.")
        return self
