from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.manifest.exception import (
    SEPluginManifestInvalidDescription,
    SEPluginManifestInvalidHomepage,
    SEPluginManifestInvalidLicense,
    SEPluginManifestInvalidName,
    SEPluginManifestInvalidRepository,
    SEPluginManifestInvalidVersion,
)


class PluginManifest(BaseModel):
    """Manifest of a plugin, with the keys the marketplaces document.

    Attributes:
        KEBAB_CASE (ClassVar[re.Pattern[str]]): Pattern of a kebab-case word.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        name (str): Name of the plugin.
        version (str): Version of the plugin.
        description (str): What the plugin does.
        homepage (str): Home page of the plugin.
        repository (str): Source repository of the plugin.
        license (str): Licence of the plugin.
    """

    KEBAB_CASE: ClassVar[re.Pattern[str]] = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="Name of the plugin.")
    version: str = Field(description="Version of the plugin.")
    description: str = Field(description="What the plugin does.")
    homepage: str = Field(description="Home page of the plugin.")
    repository: str = Field(description="Source repository of the plugin.")
    license: str = Field(description="Licence of the plugin.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a kebab-case word.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The name, stripped.

        Raises:
            SEPluginManifestInvalidName: If the value is not a kebab-case word.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.KEBAB_CASE.fullmatch(text):
                return text
        raise SEPluginManifestInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a kebab-case word, such as ticket-plan.",
        )

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that the version is not blank.

        Args:
            value (JsonValue): The raw version.

        Returns:
            str: The version, stripped.

        Raises:
            SEPluginManifestInvalidVersion: If the value is not a non-blank string.
        """
        if isinstance(value, str):
            text = value.strip()
            if text:
                return text
        raise SEPluginManifestInvalidVersion(
            f"Invalid version: {value!r}.",
            "Must be a non-blank string.",
        )

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> str:
        """Check that the description is not blank.

        Args:
            value (JsonValue): The raw description.

        Returns:
            str: The description, stripped.

        Raises:
            SEPluginManifestInvalidDescription: If the value is not a non-blank string.
        """
        if isinstance(value, str):
            text = value.strip()
            if text:
                return text
        raise SEPluginManifestInvalidDescription(
            f"Invalid description: {value!r}.",
            "Must be a non-blank string.",
        )

    @field_validator("homepage", mode="before")
    def validate_homepage(cls, value: JsonValue) -> str:
        """Check that the homepage is an HTTPS address.

        Args:
            value (JsonValue): The raw homepage.

        Returns:
            str: The homepage, stripped.

        Raises:
            SEPluginManifestInvalidHomepage: If the value is not an HTTPS address.
        """
        if isinstance(value, str):
            text = value.strip()
            if text.startswith("https://") and text != "https://":
                return text
        raise SEPluginManifestInvalidHomepage(
            f"Invalid homepage: {value!r}.",
            "Must be an address starting with 'https://'.",
        )

    @field_validator("repository", mode="before")
    def validate_repository(cls, value: JsonValue) -> str:
        """Check that the repository is an HTTPS address.

        Args:
            value (JsonValue): The raw repository.

        Returns:
            str: The repository, stripped.

        Raises:
            SEPluginManifestInvalidRepository: If the value is not an HTTPS address.
        """
        if isinstance(value, str):
            text = value.strip()
            if text.startswith("https://") and text != "https://":
                return text
        raise SEPluginManifestInvalidRepository(
            f"Invalid repository: {value!r}.",
            "Must be an address starting with 'https://'.",
        )

    @field_validator("license", mode="before")
    def validate_license(cls, value: JsonValue) -> str:
        """Check that the licence is not blank.

        Args:
            value (JsonValue): The raw licence.

        Returns:
            str: The licence, stripped.

        Raises:
            SEPluginManifestInvalidLicense: If the value is not a non-blank string.
        """
        if isinstance(value, str):
            text = value.strip()
            if text:
                return text
        raise SEPluginManifestInvalidLicense(
            f"Invalid license: {value!r}.",
            "Must be a non-blank string.",
        )
