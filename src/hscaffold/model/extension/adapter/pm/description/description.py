from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.description.exception import (
    SEToolDescriptionInvalidCapabilities,
    SEToolDescriptionInvalidInterfaceVersion,
    SEToolDescriptionInvalidToolId,
)
from hscaffold.model.extension.adapter.pm.enums import PmCapability
from hscaffold.model.extension.adapter.pm.model import PmModel


class ToolDescription(PmModel):
    """The answer of ``describe()``: the tool, the interface version and the capabilities.

    Attributes:
        tool_id (str): The tool's ID.
        interface_version (str): The interface version the adapter implements.
        capabilities (List[PmCapability]): The capabilities the tool offers, in order.
    """

    tool_id: str = Field(description="The tool's ID.")
    interface_version: str = Field(description="The interface version the adapter implements.")
    capabilities: List[PmCapability] = Field(default=[], description="The capabilities the tool offers, in order.")

    @field_validator("tool_id", mode="before")
    def validate_tool_id(cls, value: JsonValue) -> str:
        """Check that the tool id is a non-empty string.

        Args:
            value (JsonValue): The raw tool id.

        Returns:
            str: The stripped tool id.

        Raises:
            SEToolDescriptionInvalidToolId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEToolDescriptionInvalidToolId(
                f"Invalid tool_id: {value!r}.",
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
            SEToolDescriptionInvalidInterfaceVersion: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEToolDescriptionInvalidInterfaceVersion(
                f"Invalid interface_version: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("capabilities", mode="before")
    def validate_capabilities(cls, value: JsonValue) -> List[PmCapability]:
        """Check that the capabilities are a list of distinct capabilities.

        Args:
            value (JsonValue): The raw capabilities.

        Returns:
            List[PmCapability]: The capabilities, empty if none.

        Raises:
            SEToolDescriptionInvalidCapabilities: If the value is not a list of distinct capabilities.
        """
        if value is None:
            return []
        valid = {capability.value for capability in PmCapability}
        if not isinstance(value, (list, tuple)):
            raise SEToolDescriptionInvalidCapabilities(
                f"Invalid capabilities: {value!r}.",
                "Must be a list of capabilities.",
            )
        capabilities: List[PmCapability] = []
        for item in value:
            if isinstance(item, PmCapability):
                capability = item
            elif isinstance(item, str) and item in valid:
                capability = PmCapability(item)
            else:
                raise SEToolDescriptionInvalidCapabilities(
                    f"Invalid capabilities: {value!r}.",
                    f"Must hold only {', '.join(sorted(valid))}.",
                )
            if capability in capabilities:
                raise SEToolDescriptionInvalidCapabilities(
                    f"Invalid capabilities: {value!r}.",
                    "Must hold each capability once.",
                )
            capabilities.append(capability)
        return capabilities
