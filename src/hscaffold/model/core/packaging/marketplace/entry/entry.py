from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.entry.exception import (
    SECatalogueEntryInvalidDescription,
    SECatalogueEntryInvalidName,
    SECatalogueEntryInvalidSource,
    SECatalogueEntryInvalidVersion,
)


class CatalogueEntry(BaseModel):
    """One plugin listed in a marketplace catalogue.

    Attributes:
        KEBAB_CASE (ClassVar[re.Pattern[str]]): Pattern of a kebab-case word.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        name (str): Name of the listed plugin.
        source (str): Path of the plugin, from the catalogue's root.
        description (str): What the plugin does.
        version (str): Version of the plugin.
    """

    KEBAB_CASE: ClassVar[re.Pattern[str]] = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="Name of the listed plugin.")
    source: str = Field(description="Path of the plugin, from the catalogue's root.")
    description: str = Field(description="What the plugin does.")
    version: str = Field(description="Version of the plugin.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a kebab-case word.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name, stripped.

        Raises:
            SECatalogueEntryInvalidName: If the value is not a kebab-case word.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.KEBAB_CASE.fullmatch(text):
                return text
        raise SECatalogueEntryInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a kebab-case word, such as ticket-plan.",
        )

    @field_validator("source", mode="before")
    def validate_source(cls, value: JsonValue) -> str:
        """Check that the source is a path starting with ``./``.

        Args:
            value (JsonValue): The raw source.

        Returns:
            str: The source, stripped.

        Raises:
            SECatalogueEntryInvalidSource: If the value is not a string starting with ``./``.
        """
        if isinstance(value, str):
            text = value.strip()
            if text.startswith("./"):
                return text
        raise SECatalogueEntryInvalidSource(
            f"Invalid source: {value!r}.",
            "Must be a path starting with './'.",
        )

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> str:
        """Check that the description is not blank.

        Args:
            value (JsonValue): The raw description.

        Returns:
            str: The description, stripped.

        Raises:
            SECatalogueEntryInvalidDescription: If the value is not a non-blank string.
        """
        if isinstance(value, str):
            text = value.strip()
            if text:
                return text
        raise SECatalogueEntryInvalidDescription(
            f"Invalid description: {value!r}.",
            "Must be a non-blank string.",
        )

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that the version is not blank.

        Args:
            value (JsonValue): The raw version.

        Returns:
            str: The version, stripped.

        Raises:
            SECatalogueEntryInvalidVersion: If the value is not a non-blank string.
        """
        if isinstance(value, str):
            text = value.strip()
            if text:
                return text
        raise SECatalogueEntryInvalidVersion(
            f"Invalid version: {value!r}.",
            "Must be a non-blank string.",
        )
