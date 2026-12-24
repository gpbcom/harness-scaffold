from __future__ import annotations

# Standard library imports
from typing import Dict, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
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
        properties (Dict[str, JsonValue]): The property values, keyed by property name.
    """

    id: Optional[str] = Field(default=None, description="Notion's id of the page.")
    url: Optional[str] = Field(default=None, description="The address of the page.")
    archived: bool = Field(default=False, description="Whether the page is archived.")
    properties: Dict[str, JsonValue] = Field(
        default_factory=dict, description="The property values, keyed by property name."
    )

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
    def validate_properties(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that the properties are a mapping keyed by names, ``None`` becoming an empty one.

        Args:
            value (JsonValue): The raw properties.

        Returns:
            Dict[str, JsonValue]: The properties, as Notion writes them.

        Raises:
            SENotionPageInvalidProperties: If the value is no mapping or a key is no string or is empty.
        """
        if value is None:
            return {}
        if not isinstance(value, dict) or not all(isinstance(key, str) and key.strip() for key in value):
            raise SENotionPageInvalidProperties(
                f"Invalid properties: {value!r}.",
                "Must be a mapping keyed by non-empty strings.",
            )
        return value
