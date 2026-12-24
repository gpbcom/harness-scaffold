from __future__ import annotations

# Standard library imports
import re
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.screen.owner.exception import (
    SEOwnerScreensInvalidItems,
    SEOwnerScreensInvalidOwner,
    SEOwnerScreensOwnerMismatch,
)
from hscaffold.model.module.spec.inventory.item.item import SpecInventoryItem


class OwnerScreens(BaseModel):
    """The screen items of the coverage file of one owner.

    Attributes:
        owner (str): The feature (``F<n>``), the ticket (``T<nn>``) or ``unowned``.
        items (List[SpecInventoryItem]): The screen items of this owner, at least one.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    owner: str = Field(description="The feature, the ticket or unowned.")
    items: List[SpecInventoryItem] = Field(description="The screen items of this owner.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> str:
        """Check that ``owner`` is a feature, a ticket or ``unowned``, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The owner.

        Raises:
            SEOwnerScreensInvalidOwner: If the value is none of them.
        """
        text = value.strip() if isinstance(value, str) else ""
        if text != SpecInventoryItem.UNOWNED and not re.match(SpecInventoryItem.OWNER_PATTERN, text):
            raise SEOwnerScreensInvalidOwner(f"Invalid owner: {value!r}.", "Must be F<n>, T<nn> or unowned.")
        return text

    @field_validator("items", mode="before")
    def validate_items(cls, value: JsonValue) -> JsonValue:
        """Check that ``items`` is a list of inventory items and not empty.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEOwnerScreensInvalidItems: If the value is not a non-empty list of inventory items.
        """
        if (
            not isinstance(value, list)
            or not value
            or not all(isinstance(item, (SpecInventoryItem, dict)) for item in value)
        ):
            raise SEOwnerScreensInvalidItems("Invalid items.", "Must be a non-empty list of inventory items.")
        return value

    @model_validator(mode="after")
    def validate_item_owners(self) -> OwnerScreens:  # noqa: N804
        """Check that every item has the owner of the list.

        Returns:
            OwnerScreens: The model.

        Raises:
            SEOwnerScreensOwnerMismatch: If an item has another owner.
        """
        if any(item.owner != self.owner for item in self.items):
            raise SEOwnerScreensOwnerMismatch(
                f"An item does not have the owner {self.owner!r}.", "Must list the items of one owner only."
            )
        return self
