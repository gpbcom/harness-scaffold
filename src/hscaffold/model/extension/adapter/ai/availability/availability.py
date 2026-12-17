from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.availability.exception import (
    SEToolAvailabilityInconsistent,
    SEToolAvailabilityInvalidHeadless,
    SEToolAvailabilityInvalidInstalled,
    SEToolAvailabilityInvalidVersion,
)


class ToolAvailability(BaseModel):
    """Whether an AI coding tool is installed, its version and whether it runs headless.

    Attributes:
        installed (bool): Whether the tool is installed.
        version (Optional[str]): The tool's version, if known.
        headless (bool): Whether the tool can run without a person.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    installed: bool = Field(description="Whether the tool is installed.")
    version: Optional[str] = Field(default=None, description="The tool's version, if known.")
    headless: bool = Field(default=False, description="Whether the tool can run without a person.")

    @field_validator("installed", mode="before")
    def validate_installed_field(cls, value: JsonValue) -> bool:
        """Check that ``installed`` is a bool.

        Args:
            value (JsonValue): The raw value.

        Returns:
            bool: The value.

        Raises:
            SEToolAvailabilityInvalidInstalled: If the value is not a bool.
        """
        if not isinstance(value, bool):
            raise SEToolAvailabilityInvalidInstalled(
                f"Invalid installed: {value!r}.",
                "Must be true or false.",
            )
        return value

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> Optional[str]:
        """Check that the version is a non-empty string when given.

        Args:
            value (JsonValue): The raw version.

        Returns:
            Optional[str]: The stripped version, or None.

        Raises:
            SEToolAvailabilityInvalidVersion: If the value is not a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEToolAvailabilityInvalidVersion(
                f"Invalid version: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("headless", mode="before")
    def validate_headless(cls, value: JsonValue) -> bool:
        """Check that ``headless`` is a bool.

        Args:
            value (JsonValue): The raw value.

        Returns:
            bool: The value, False if None.

        Raises:
            SEToolAvailabilityInvalidHeadless: If the value is not a bool.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEToolAvailabilityInvalidHeadless(
                f"Invalid headless: {value!r}.",
                "Must be true or false.",
            )
        return value

    @model_validator(mode="after")
    def validate_installed(self) -> ToolAvailability:  # noqa: N804
        """Check that a tool that is not installed has no version and no headless mode.

        Returns:
            ToolAvailability: This model.

        Raises:
            SEToolAvailabilityInconsistent: If the tool is not installed and has either.
        """
        if not self.installed and (self.headless or self.version is not None):
            raise SEToolAvailabilityInconsistent(
                f"Inconsistent availability: version {self.version!r} and headless {self.headless!r}.",
                "Must have no version and no headless mode when the tool is not installed.",
            )
        return self
