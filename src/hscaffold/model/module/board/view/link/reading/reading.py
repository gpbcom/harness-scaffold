from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.link.reading.entry.entry import LinkEntry
from hscaffold.model.module.board.view.link.reading.exception import (
    SELinkReadingDuplicateTicket,
    SELinkReadingInvalidEntries,
    SELinkReadingInvalidWarnings,
)


class LinkReading(BaseModel):
    """The links read for the board, and the warnings of the reading (UC-F6-03).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates defaults and reads kebab-case
            aliases and field names.
        entries (List[LinkEntry]): The link of each ticket, one entry per roadmap id.
        warnings (List[str]): What could not be read.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    entries: List[LinkEntry] = Field(default=[], description="The link of each ticket.")
    warnings: List[str] = Field(default=[], description="What could not be read.")

    @field_validator("entries", mode="before")
    def validate_entries(cls, value: JsonValue) -> JsonValue:
        """Check that ``entries`` is a list of link entries or their mappings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The link entries, for Pydantic to build.

        Raises:
            SELinkReadingInvalidEntries: If the value is no list, or holds an item that is no mapping or model.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, LinkEntry)) for item in value):
            raise SELinkReadingInvalidEntries(f"Invalid entries: {value!r}.", "Must be a list of link entries.")
        return list(value)

    @field_validator("warnings", mode="before")
    def validate_warnings(cls, value: JsonValue) -> List[str]:
        """Check that ``warnings`` is a list of non-empty strings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped warnings.

        Raises:
            SELinkReadingInvalidWarnings: If the value is no list, or holds an item that is no non-empty string.
        """
        if value is None:
            return []
        items = value if isinstance(value, (list, tuple)) else [None]
        texts = [item.strip() if isinstance(item, str) else "" for item in items]
        if not all(texts):
            raise SELinkReadingInvalidWarnings(f"Invalid warnings: {value!r}.", "Must be a list of non-empty strings.")
        return texts

    @model_validator(mode="after")
    def validate_distinct(self) -> LinkReading:  # noqa: N804
        """Check that the entries have distinct roadmap ids.

        Returns:
            LinkReading: The model.

        Raises:
            SELinkReadingDuplicateTicket: If two entries share a roadmap id.
        """
        if len({entry.roadmap_id for entry in self.entries}) != len(self.entries):
            raise SELinkReadingDuplicateTicket(
                f"Invalid entries: {[entry.roadmap_id for entry in self.entries]!r}.",
                "Every roadmap id must appear once.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def link_of(self, roadmap_id: str) -> BoardLink:
        """Give the link of a ticket.

        Args:
            roadmap_id (str): The roadmap id of the ticket.

        Returns:
            BoardLink: The link, or an empty one when the ticket has no entry.
        """
        return next((entry.link for entry in self.entries if entry.roadmap_id == roadmap_id), BoardLink())
