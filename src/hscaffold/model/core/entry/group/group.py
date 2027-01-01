from __future__ import annotations

# Standard library imports
from typing import Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.count.exception import SEInvalidCountEntryException
from hscaffold.model.core.entry.group.exception import (
    SECountGroupInvalidCounts,
    SECountGroupInvalidKey,
)


class CountGroup(BaseModel):
    """A named group of counts, written as a mapping and held as a list (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        key (str): The name of the group, never empty.
        counts (List[CountEntry]): The counts, each name once, dumped as the mapping of name to count.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The name of the group.")
    counts: List[CountEntry] = Field(default=[], description="The named counts of the group, each name once.")

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty string, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The key, never stripped.

        Raises:
            SECountGroupInvalidKey: If the value is no string or is empty.
        """
        if isinstance(value, str) and value:
            return value
        raise SECountGroupInvalidKey(
            f"Invalid key: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("counts", mode="before")
    def validate_counts(cls, value: Union[JsonValue, List[CountEntry]]) -> List[CountEntry]:
        """Read ``counts`` from a mapping of name to count or from a list, and turn ``None`` into the default.

        Args:
            value (Union[JsonValue, List[CountEntry]]): The raw input.

        Returns:
            List[CountEntry]: The counts, in their order.

        Raises:
            SECountGroupInvalidCounts: If the value is no mapping or list, holds an invalid count or names a
                count twice.
        """
        if value is None:
            return []
        refusal = SECountGroupInvalidCounts(
            f"Invalid counts: {value!r}.",  # noqa: E501
            "Must map each name once to a whole number.",
        )
        items: List[Union[JsonValue, CountEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": name, "count": count} for name, count in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            entries = [CountEntry.model_validate(item) for item in items]
        except (SEInvalidCountEntryException, ValidationError) as error:
            raise refusal from error
        if len({entry.key for entry in entries}) != len(entries):
            raise refusal
        return entries

    @field_serializer("counts")
    def serialize_counts(self, counts: List[CountEntry]) -> Dict[str, int]:
        """Write ``counts`` back as the mapping of name to count.

        Args:
            counts (List[CountEntry]): The counts of the group.

        Returns:
            Dict[str, int]: The count of each name, in the list's order.
        """
        return {entry.key: entry.count for entry in counts}
