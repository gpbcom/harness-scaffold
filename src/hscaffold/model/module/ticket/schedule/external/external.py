from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.schedule.external.exception import (
    SEExternalGroupInvalidItems,
    SEExternalGroupInvalidKey,
)


class ExternalGroup(BaseModel):
    """The external items of one group of the ticket graph, where it would otherwise hold a dictionary (D66).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        key (str): The name of the group, never empty.
        items (List[List[str]]): The items of the group, each a list of texts, in their order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="The name of the group.")
    items: List[List[str]] = Field(default=[], description="The external items of the group.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("key", mode="before")
    def validate_key(cls, value: JsonValue) -> str:
        """Check that ``key`` is a non-empty string, kept as given.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The key, never stripped.

        Raises:
            SEExternalGroupInvalidKey: If the value is no string or is empty.
        """
        if isinstance(value, str) and value:
            return value
        raise SEExternalGroupInvalidKey(
            f"Invalid key: {value!r}.",  # noqa: E501
            "Must be a non-empty string.",
        )

    @field_validator("items", mode="before")
    def validate_items(cls, value: JsonValue) -> List[List[str]]:
        """Check that ``items`` is a list of lists of non-empty strings, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[List[str]]: The items, in their order.

        Raises:
            SEExternalGroupInvalidItems: If the value has another shape or holds an empty string.
        """
        if value is None:
            return []
        rows = value if isinstance(value, list) else []
        items = [[text for text in row if isinstance(text, str) and text] for row in rows if isinstance(row, list)]
        if not isinstance(value, list) or items != value:
            raise SEExternalGroupInvalidItems(
                f"Invalid items: {value!r}.",  # noqa: E501
                "Must be a list of lists of non-empty strings.",
            )
        return items
