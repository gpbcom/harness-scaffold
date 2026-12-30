from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.exception import (
    SEBoardRegisterDuplicateItem,
    SEBoardRegisterInvalidItems,
    SEBoardRegisterInvalidUrl,
    SEBoardRegisterItemWithoutToolId,
)


class BoardRegister(BaseModel):
    """The content of the tracked board file ``.hscaffold/board.json`` (E-F6-01, BR-F6-02).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case aliases and field names.
        url (Optional[str]): The address of the board.
        items (List[BoardRecord]): The items of the board, one per roadmap id.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
    )

    url: Optional[str] = Field(default=None, description="The address of the board.")
    items: List[BoardRecord] = Field(default=[], description="The items of the board, one per roadmap id.")

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> Optional[str]:
        """Check that ``url`` is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped address, or ``None``.

        Raises:
            SEBoardRegisterInvalidUrl: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEBoardRegisterInvalidUrl(f"Invalid url: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("items", mode="before")
    def validate_items_field(cls, value: JsonValue) -> JsonValue:
        """Check that ``items`` is a list of records or their mappings, and give ``None`` the empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The items, for Pydantic to build.

        Raises:
            SEBoardRegisterInvalidItems: If the value is no list, or holds an item that is no record.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEBoardRegisterInvalidItems(f"Invalid items: {value!r}.", "Must be a list of board records.")
        if not all(isinstance(item, (dict, BoardRecord)) for item in value):
            raise SEBoardRegisterInvalidItems(f"Invalid items: {value!r}.", "Every item must be a board record.")
        return list(value)

    @model_validator(mode="after")
    def validate_items(self) -> BoardRegister:  # noqa: N804
        """Check that the items have distinct roadmap ids and each has a tool id.

        Returns:
            BoardRegister: The model.

        Raises:
            SEBoardRegisterDuplicateItem: If two items share a roadmap id.
            SEBoardRegisterItemWithoutToolId: If an item has no tool id.
        """
        seen: List[str] = []
        for item in self.items:
            if item.roadmap_id in seen:
                raise SEBoardRegisterDuplicateItem(
                    f"Invalid items: {item.roadmap_id!r} appears twice.", "Every roadmap id must appear once."
                )
            if item.tool_id is None:
                raise SEBoardRegisterItemWithoutToolId(
                    f"Invalid items: {item.roadmap_id!r} has no tool_id.", "Register an item once it is created."
                )
            seen.append(item.roadmap_id)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, roadmap_id: str) -> Optional[BoardRecord]:
        """Find the item with a roadmap id.

        Args:
            roadmap_id (str): The roadmap id to look for.

        Returns:
            Optional[BoardRecord]: The item, or ``None``.
        """
        return next((item for item in self.items if item.roadmap_id == roadmap_id), None)

    def added(self, record: BoardRecord) -> BoardRegister:
        """Build a register with a record appended at the end.

        Args:
            record (BoardRecord): The record to append.

        Returns:
            BoardRegister: The new validated register.
        """
        return BoardRegister(url=self.url, items=[*self.items, record])

    def replaced(self, record: BoardRecord) -> BoardRegister:
        """Build a register with the record of the same roadmap id replaced in place.

        Args:
            record (BoardRecord): The record that takes the place of the item with its roadmap id.

        Returns:
            BoardRegister: The new validated register, equal to this one when no item has that roadmap id.
        """
        items = [record if item.roadmap_id == record.roadmap_id else item for item in self.items]
        return BoardRegister(url=self.url, items=items)

    def located(self, url: Optional[str]) -> BoardRegister:
        """Build a register whose board address is replaced.

        Args:
            url (Optional[str]): The new address, or ``None``.

        Returns:
            BoardRegister: The new validated register.
        """
        return BoardRegister(url=url, items=self.items)
