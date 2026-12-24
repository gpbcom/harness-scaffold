from __future__ import annotations

# Standard library imports
from typing import ClassVar, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.scoop.architecture.architecture import ScoopArchitecture
from hscaffold.model.core.packaging.scoop.document.exception import (
    SEScoopDocumentInvalidArchitecture,
    SEScoopDocumentInvalidBin,
    SEScoopDocumentInvalidDescription,
    SEScoopDocumentInvalidHomepage,
    SEScoopDocumentInvalidLicense,
    SEScoopDocumentInvalidVersion,
)


class ScoopDocument(BaseModel):
    """The content of a Scoop manifest, its fields in the order they are written.

    Attributes:
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        version (str): Version of the release.
        description (str): One-line description of the program.
        homepage (str): Home page of the program.
        license (str): Licence of the program.
        architecture (ScoopArchitecture): Installers, by architecture.
        bin (str): Name of the program inside the archive.
    """

    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    version: str = Field(description="The version of the release.")
    description: str = Field(description="The one-line description of the program.")
    homepage: str = Field(description="The HTTP address of the home page.")
    license: str = Field(description="The licence of the program.")
    architecture: ScoopArchitecture = Field(description="The installers, by architecture.")
    bin: str = Field(description="The name of the program inside the archive.")

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that the version is not empty.

        Args:
            value (JsonValue): The raw version.

        Returns:
            str: The version, stripped.

        Raises:
            SEScoopDocumentInvalidVersion: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEScoopDocumentInvalidVersion(
            f"Invalid version: {value!r}.",
            "Must be a non-empty string.",
        )

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> str:
        """Check that the description is not empty.

        Args:
            value (JsonValue): The raw description.

        Returns:
            str: The description, stripped.

        Raises:
            SEScoopDocumentInvalidDescription: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEScoopDocumentInvalidDescription(
            f"Invalid description: {value!r}.",
            "Must be a non-empty string.",
        )

    @field_validator("homepage", mode="before")
    def validate_homepage(cls, value: JsonValue) -> str:
        """Check that the home page is an HTTP address.

        Args:
            value (JsonValue): The raw address.

        Returns:
            str: The address, stripped.

        Raises:
            SEScoopDocumentInvalidHomepage: If the value is not an HTTP address.
        """
        if isinstance(value, str):
            text = value.strip()
            if text.startswith(("http://", "https://")):
                return text
        raise SEScoopDocumentInvalidHomepage(
            f"Invalid homepage: {value!r}.",
            "Must be a string starting with http:// or https://.",
        )

    @field_validator("license", mode="before")
    def validate_license(cls, value: JsonValue) -> str:
        """Check that the licence is not empty.

        Args:
            value (JsonValue): The raw licence.

        Returns:
            str: The licence, stripped.

        Raises:
            SEScoopDocumentInvalidLicense: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEScoopDocumentInvalidLicense(
            f"Invalid license: {value!r}.",
            "Must be a non-empty string.",
        )

    @field_validator("architecture", mode="before")
    def validate_architecture(cls, value: Union[JsonValue, ScoopArchitecture]) -> ScoopArchitecture:
        """Check that the value holds the installers.

        Args:
            value (Union[JsonValue, ScoopArchitecture]): The raw architectures.

        Returns:
            ScoopArchitecture: The installers, by architecture.

        Raises:
            SEScoopDocumentInvalidArchitecture: If the value is not an architecture.
        """
        if isinstance(value, ScoopArchitecture):
            return value
        if isinstance(value, dict):
            return ScoopArchitecture.model_validate(value)
        raise SEScoopDocumentInvalidArchitecture(
            f"Invalid architecture: {value!r}.",
            "Must be an architecture or its keys and values.",
        )

    @field_validator("bin", mode="before")
    def validate_bin(cls, value: JsonValue) -> str:
        """Check that the program name is not empty.

        Args:
            value (JsonValue): The raw program name.

        Returns:
            str: The program name, stripped.

        Raises:
            SEScoopDocumentInvalidBin: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEScoopDocumentInvalidBin(
            f"Invalid bin: {value!r}.",
            "Must be a non-empty string.",
        )
