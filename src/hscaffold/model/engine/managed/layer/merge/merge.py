from __future__ import annotations

# Standard library imports
from typing import List, Set, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.merge.exception import (
    SEPackMergeDuplicateItem,
    SEPackMergeInvalidItems,
    SEPackMergeInvalidOverlaps,
)
from hscaffold.model.engine.managed.layer.overlap.overlap import PackOverlap


class PackMerge(BaseModel):
    """The result of a three-way merge.

    Attributes:
        items (List[PackItem]): The merged items, one at most for each key.
        overlaps (List[PackOverlap]): The changes of both sides on one setting.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    items: List[PackItem] = Field(description="The merged items, one at most for each key.")
    overlaps: List[PackOverlap] = Field(default_factory=list, description="The changes of both sides on one setting.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("items", mode="before")
    def validate_items(cls, value: Union[JsonValue, List[PackItem]]) -> Union[List[JsonValue], List[PackItem]]:
        """Check that ``items`` is a list.

        Args:
            value (Union[JsonValue, List[PackItem]]): The raw input.

        Returns:
            Union[List[JsonValue], List[PackItem]]: The list.

        Raises:
            SEPackMergeInvalidItems: If the value is no list.
        """
        if not isinstance(value, list):
            raise SEPackMergeInvalidItems(f"Invalid items: {value!r}.", "Must be a list of items.")
        return value

    @field_validator("overlaps", mode="before")
    def validate_overlaps(cls, value: Union[JsonValue, List[PackOverlap]]) -> Union[List[JsonValue], List[PackOverlap]]:
        """Check that ``overlaps`` is a list.

        Args:
            value (Union[JsonValue, List[PackOverlap]]): The raw input.

        Returns:
            Union[List[JsonValue], List[PackOverlap]]: The list, empty for ``None``.

        Raises:
            SEPackMergeInvalidOverlaps: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEPackMergeInvalidOverlaps(f"Invalid overlaps: {value!r}.", "Must be a list of overlaps.")
        return value

    @model_validator(mode="after")
    def validate_unique_keys(self) -> PackMerge:  # noqa: N804
        """Check that no two items have one key.

        Returns:
            PackMerge: The merge.

        Raises:
            SEPackMergeDuplicateItem: If two items have one key.
        """
        seen: Set[str] = set()
        for item in self.items:
            if item.key in seen:
                raise SEPackMergeDuplicateItem(
                    f"Invalid items: two items have the key {item.key!r}.", "Must hold one item for each key."
                )
            seen.add(item.key)
        return self

    @property
    def clean(self) -> bool:
        """Check that the merge left nothing to choose.

        Returns:
            bool: ``True`` when ``overlaps`` is empty.
        """
        return not self.overlaps
