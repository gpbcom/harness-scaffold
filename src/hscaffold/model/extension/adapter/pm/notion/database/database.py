from __future__ import annotations

# Standard library imports
from typing import Dict, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.model import PmModel
from hscaffold.model.extension.adapter.pm.notion.database.exception import (
    SENotionDatabaseInvalidId,
    SENotionDatabaseInvalidName,
    SENotionDatabaseInvalidProperties,
    SENotionDatabaseInvalidUrl,
)


class NotionDatabase(PmModel):
    """One Notion database as the adapter reads it.

    Attributes:
        id (Optional[str]): Notion's id of the database.
        name (Optional[str]): The plain text of the database title.
        url (Optional[str]): The address of the database.
        properties (Dict[str, JsonValue]): The property schema, keyed by property name.
    """

    id: Optional[str] = Field(default=None, description="Notion's id of the database.")
    name: Optional[str] = Field(default=None, description="The plain text of the database title.")
    url: Optional[str] = Field(default=None, description="The address of the database.")
    properties: Dict[str, JsonValue] = Field(
        default_factory=dict, description="The property schema, keyed by property name."
    )

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> Optional[str]:
        """Check that the id is absent or a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            Optional[str]: The stripped id, or ``None``.

        Raises:
            SENotionDatabaseInvalidId: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SENotionDatabaseInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> Optional[str]:
        """Check that the name is absent or a string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            Optional[str]: The stripped name, or ``None``.

        Raises:
            SENotionDatabaseInvalidName: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return None
        if not isinstance(value, str):
            raise SENotionDatabaseInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a string.",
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
            SENotionDatabaseInvalidUrl: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SENotionDatabaseInvalidUrl(
                f"Invalid url: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("properties", mode="before")
    def validate_properties(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that the properties are a mapping keyed by names, ``None`` becoming an empty one.

        Args:
            value (JsonValue): The raw properties.

        Returns:
            Dict[str, JsonValue]: The properties, as Notion writes them.

        Raises:
            SENotionDatabaseInvalidProperties: If the value is no mapping or a key is no string or is empty.
        """
        if value is None:
            return {}
        if not isinstance(value, dict) or not all(isinstance(key, str) and key.strip() for key in value):
            raise SENotionDatabaseInvalidProperties(
                f"Invalid properties: {value!r}.",
                "Must be a mapping keyed by non-empty strings.",
            )
        return value
