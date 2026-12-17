from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.git.description.exception import (
    SEGitHostDescriptionInvalidCapabilities,
    SEGitHostDescriptionInvalidId,
    SEGitHostDescriptionInvalidInterfaceVersion,
)
from hscaffold.model.extension.adapter.git.enums import GitHostCapability


class GitHostDescription(BaseModel):
    """The answer of ``describe()``: who the adapter is and what it offers.

    Attributes:
        id (str): The identifier of the adapter.
        interface_version (str): The version of the interface the adapter implements.
        capabilities (List[GitHostCapability]): The capabilities the adapter offers.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(description="The identifier of the adapter.")
    interface_version: str = Field(description="The version of the interface the adapter implements.")
    capabilities: List[GitHostCapability] = Field(
        default_factory=list, description="The capabilities the adapter offers."
    )

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SEGitHostDescriptionInvalidId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitHostDescriptionInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("interface_version", mode="before")
    def validate_interface_version(cls, value: JsonValue) -> str:
        """Check that the interface version is a non-empty string.

        Args:
            value (JsonValue): The raw interface version.

        Returns:
            str: The stripped interface version.

        Raises:
            SEGitHostDescriptionInvalidInterfaceVersion: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEGitHostDescriptionInvalidInterfaceVersion(
                f"Invalid interface_version: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("capabilities", mode="before")
    def validate_capabilities(cls, value: JsonValue) -> List[GitHostCapability]:
        """Check that the capabilities are distinct ``GitHostCapability`` members or values.

        Args:
            value (JsonValue): The raw capabilities.

        Returns:
            List[GitHostCapability]: The capabilities, or an empty list for ``None``.

        Raises:
            SEGitHostDescriptionInvalidCapabilities: If the value is not a list of distinct capabilities.
        """
        if value is None:
            return []
        known = {capability.value for capability in GitHostCapability}
        if not isinstance(value, list) or any(
            not isinstance(item, GitHostCapability) and not (isinstance(item, str) and item in known) for item in value
        ):
            raise SEGitHostDescriptionInvalidCapabilities(
                f"Invalid capabilities: {value!r}.",
                f"Must be a list of {', '.join(sorted(known))}.",
            )
        capabilities = [GitHostCapability(str(item)) for item in value]
        if len(set(capabilities)) != len(capabilities):
            raise SEGitHostDescriptionInvalidCapabilities(
                f"Invalid capabilities: {value!r}.",
                "Must hold each capability once.",
            )
        return capabilities
