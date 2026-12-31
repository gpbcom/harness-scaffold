from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.module.rule.hook.owner.exception import (
    SEFailureOwnersInvalidOpenTickets,
    SEFailureOwnersInvalidOtherFiles,
    SEFailureOwnersInvalidOwn,
)
from hscaffold.model.module.ticket.plan.holding.exception import SEInvalidTicketHoldingException
from hscaffold.model.module.ticket.plan.holding.holding import TicketHolding


class FailureOwners(BaseModel):
    """Who holds each file a failed check names, so that a worker is sent back only for its own (UC-F7-04).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        own (List[str]): The worker's own files, POSIX paths relative to the repository.
        other_files (List[str]): Every file of the ticket's other tasks.
        open_tickets (List[TicketHolding]): The files each other open ticket holds.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    own: List[str] = Field(
        default_factory=list, description="The worker's own files, POSIX paths relative to the repository."
    )
    other_files: List[str] = Field(default_factory=list, description="Every file of the ticket's other tasks.")
    open_tickets: List[TicketHolding] = Field(
        default_factory=list, description="The files each other open ticket holds."
    )

    @field_validator("own", mode="before")
    def validate_own(cls, value: JsonValue) -> List[str]:
        """Check that ``own`` is a list of non-empty strings, strip them, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SEFailureOwnersInvalidOwn: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEFailureOwnersInvalidOwn(
                f"Invalid own: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("other_files", mode="before")
    def validate_other_files(cls, value: JsonValue) -> List[str]:
        """Check that ``other_files`` is a list of non-empty strings, strip them, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths.

        Raises:
            SEFailureOwnersInvalidOtherFiles: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
            raise SEFailureOwnersInvalidOtherFiles(
                f"Invalid other_files: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("open_tickets", mode="before")
    def validate_open_tickets(cls, value: JsonValue) -> List[TicketHolding]:
        """Check that ``open_tickets`` is a list of ticket holdings, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input: holdings, or mappings a holding validates.

        Returns:
            List[TicketHolding]: The holdings.

        Raises:
            SEFailureOwnersInvalidOpenTickets: If the value is no list, or an item is no valid holding.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEFailureOwnersInvalidOpenTickets(
                f"Invalid open_tickets: {value!r}.",
                "Must be a list of ticket holdings.",
            )
        try:
            return [TicketHolding.model_validate(item) for item in value]
        except (SEInvalidTicketHoldingException, ValidationError) as error:
            raise SEFailureOwnersInvalidOpenTickets(
                f"Invalid open_tickets: {value!r}.",
                "Must be a list of ticket holdings.",
            ) from error
