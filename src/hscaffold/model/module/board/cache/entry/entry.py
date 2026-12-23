from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.cache.entry.exception import (
    SECacheEntryInvalidClosed,
    SECacheEntryInvalidColumn,
    SECacheEntryInvalidRoadmapId,
)
from hscaffold.model.module.board.record.record import BoardRecord


class CacheEntry(BaseModel):
    """What the local board cache holds about one item (E-F6-01, BR-F6-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        REQUIRED (ClassVar[Dict[str, str]]): The fields that have no default, with their alias.
        roadmap_id (str): The roadmap id of the item.
        column (Optional[TicketState]): The column the item is in, or ``None`` when it is not known.
        closed (bool): Whether the item is closed.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    REQUIRED: ClassVar[Dict[str, str]] = {"roadmap_id": "roadmap-id"}

    roadmap_id: str = Field(description="The roadmap id of the item: P, E or T followed by its number.")
    column: Optional[TicketState] = Field(default=None, description="The column the item is in.")
    closed: bool = Field(default=False, description="Whether the item is closed.")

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
            SECacheEntryInvalidRoadmapId: If the value is no string or does not match the pattern.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(BoardRecord.ROADMAP_ID_PATTERN, text):
            raise SECacheEntryInvalidRoadmapId(
                f"Invalid roadmap_id: {value!r}.", "Must be a phase, epic or ticket id such as P6, E6.1 or T6.01."
            )
        return text

    @field_validator("column", mode="before")
    def validate_column(cls, value: JsonValue) -> Optional[TicketState]:
        """Check that ``column`` is ``None``, a ``TicketState`` or its exact value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[TicketState]: The state, or ``None``.

        Raises:
            SECacheEntryInvalidColumn: If the value is none of those.
        """
        if value is None:
            return None
        if isinstance(value, TicketState):
            return value
        if isinstance(value, str) and value in {member.value for member in TicketState}:
            return TicketState(value)
        raise SECacheEntryInvalidColumn(
            f"Invalid column: {value!r}.", f"Must be one of: {', '.join(member.value for member in TicketState)}."
        )

    @field_validator("closed", mode="before")
    def validate_closed(cls, value: JsonValue) -> bool:
        """Check that ``closed`` is a boolean, and give ``None`` the value ``False``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: Whether the item is closed.

        Raises:
            SECacheEntryInvalidClosed: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SECacheEntryInvalidClosed(f"Invalid closed: {value!r}.", "Must be a boolean.")
        return value
