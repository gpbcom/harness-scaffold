from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.value.exception import SEInvalidJsonEntryException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.extension.adapter.pm.model import PmModel
from hscaffold.model.extension.adapter.pm.notion.page.exception import (
    SENotionPageInvalidArchived,
    SENotionPageInvalidId,
    SENotionPageInvalidProperties,
    SENotionPageInvalidUrl,
)


class NotionPage(PmModel):
    """One Notion page, an item of the board.

    Attributes:
        id (Optional[str]): Notion's id of the page.
        url (Optional[str]): The address of the page.
        archived (bool): Whether the page is archived.
        properties (List[JsonEntry]): The property values, by property name, dumped as name to value.
    """

    id: Optional[str] = Field(default=None, description="Notion's id of the page.")
    url: Optional[str] = Field(default=None, description="The address of the page.")
    archived: bool = Field(default=False, description="Whether the page is archived.")
    properties: List[JsonEntry] = Field(default=[], description="The property values, keyed by property name.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> Optional[str]:
        """Check that the id is absent or a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            Optional[str]: The stripped id, or ``None``.

        Raises:
            SENotionPageInvalidId: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SENotionPageInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> Optional[str]:
        """Check that the url is absent or a non-empty string.

        Args:
            value (JsonValue): The raw url.

        Returns:
            Optional[str]: The stripped url, or ``None``.

        Raises:
            SENotionPageInvalidUrl: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SENotionPageInvalidUrl(
                f"Invalid url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("archived", mode="before")
    def validate_archived(cls, value: JsonValue) -> bool:
        """Check that the archived flag is a boolean, ``None`` becoming ``False``.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag.

        Raises:
            SENotionPageInvalidArchived: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SENotionPageInvalidArchived(
                f"Invalid archived: {value!r}.",
                "Must be a boolean.",
            )
        return value

    @field_validator("properties", mode="before")
    def validate_properties(cls, value: Union[JsonValue, List[JsonEntry]]) -> List[JsonEntry]:
        """Read the properties from a mapping keyed by names or from a list of entries, ``None`` becoming empty.

        Args:
            value (Union[JsonValue, List[JsonEntry]]): The raw properties.

        Returns:
            List[JsonEntry]: The properties in their order, each value as Notion writes it.

        Raises:
            SENotionPageInvalidProperties: If the value is no mapping or list, or a name is no string, is blank
                or is given twice.
        """
        if value is None:
            return []
        refusal = SENotionPageInvalidProperties(
            f"Invalid properties: {value!r}.",
            "Must be a mapping keyed by non-empty strings.",
        )
        items: List[Union[JsonValue, JsonEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": name, "value": item} for name, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            entries = [JsonEntry.model_validate(item) for item in items]
        except (SEInvalidJsonEntryException, ValidationError) as error:
            raise refusal from error
        names = {entry.key for entry in entries}
        if len(names) != len(entries) or not all(name.strip() for name in names):
            raise refusal
        return entries

    @field_serializer("properties")
    def serialize_properties(self, properties: List[JsonEntry]) -> Dict[str, JsonValue]:
        """Write the properties back as the mapping of name to value.

        Args:
            properties (List[JsonEntry]): The properties of the page.

        Returns:
            Dict[str, JsonValue]: The value of each property, in the list's order.
        """
        return {entry.key: entry.value for entry in properties}
