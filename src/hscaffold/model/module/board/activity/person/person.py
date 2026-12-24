from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.activity.person.exception import (
    SEActivityPersonBlockDuplicateTicket,
    SEActivityPersonBlockInvalidName,
    SEActivityPersonBlockInvalidPersonId,
    SEActivityPersonBlockInvalidRoles,
    SEActivityPersonBlockInvalidTickets,
)
from hscaffold.model.module.board.activity.ticket.ticket import ActivityTicketLine


class ActivityPersonBlock(BaseModel):
    """One active person and the tickets they hold (E-F9-01, BR-F9-01).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        person_id (str): The id of the person.
        name (str): The name of the person.
        roles (List[str]): The roles of the person.
        tickets (List[ActivityTicketLine]): The tickets the person holds.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    REQUIRED: ClassVar[Dict[str, str]] = {"person_id": "person-id", "name": "name"}

    person_id: str = Field(description="The id of the person.")
    name: str = Field(description="The name of the person.")
    roles: List[str] = Field(default=[], description="The roles of the person.")
    tickets: List[ActivityTicketLine] = Field(default=[], description="The tickets the person holds.")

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

    @field_validator("person_id", mode="before")
    def validate_person_id(cls, value: JsonValue) -> str:
        """Check that ``person_id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEActivityPersonBlockInvalidPersonId: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEActivityPersonBlockInvalidPersonId(f"Invalid person_id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEActivityPersonBlockInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEActivityPersonBlockInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("roles", mode="before")
    def validate_roles(cls, value: JsonValue) -> List[str]:
        """Check that ``roles`` is a list of non-empty strings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped strings.

        Raises:
            SEActivityPersonBlockInvalidRoles: If the value is no list, or holds an item that is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEActivityPersonBlockInvalidRoles(
                f"Invalid roles: {value!r}.", "Must be a list of non-empty strings."
            )
        return [item.strip() for item in value if isinstance(item, str)]

    @field_validator("tickets", mode="before")
    def validate_tickets(cls, value: Union[JsonValue, List[ActivityTicketLine]]) -> List[ActivityTicketLine]:
        """Check that ``tickets`` is a list of ``ActivityTicketLine`` or of their mappings.

        Args:
            value (Union[JsonValue, List[ActivityTicketLine]]): The raw input.

        Returns:
            List[ActivityTicketLine]: The models.

        Raises:
            SEActivityPersonBlockInvalidTickets: If the value is no list, or an item is no model and no mapping.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(entry, (ActivityTicketLine, dict)) for entry in value
        ):
            raise SEActivityPersonBlockInvalidTickets(
                f"Invalid tickets: {value!r}.", "Must be a list of ActivityTicketLine items."
            )
        return [
            entry if isinstance(entry, ActivityTicketLine) else ActivityTicketLine.model_validate(entry)
            for entry in value
        ]

    @model_validator(mode="after")
    def validate_tickets_unique(self) -> ActivityPersonBlock:  # noqa: N804
        """Check that no two tickets share a ``roadmap_id``.

        Returns:
            ActivityPersonBlock: The model.

        Raises:
            SEActivityPersonBlockDuplicateTicket: If two tickets share a ``roadmap_id``.
        """
        identifiers = [entry.roadmap_id for entry in self.tickets]
        if len(identifiers) != len(set(identifiers)):
            raise SEActivityPersonBlockDuplicateTicket(
                "Invalid tickets: a ticket is listed twice.", "Must list each ticket once."
            )
        return self
