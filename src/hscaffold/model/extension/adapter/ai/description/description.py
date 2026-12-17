from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.description.exception import (
    SEAdapterDescriptionInvalidCapabilities,
    SEAdapterDescriptionInvalidId,
    SEAdapterDescriptionInvalidName,
    SEAdapterDescriptionInvalidScopes,
)
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability


class AdapterDescription(BaseModel):
    """What an AI coding tool adapter is, the scopes it supports and the capabilities it has.

    Attributes:
        ID_PATTERN (ClassVar[str]): The pattern of a kebab-case adapter id.
        id (str): The adapter's id, in kebab-case.
        name (str): The display name of the tool.
        scopes (List[AiToolScope]): The installation scopes the adapter supports.
        capabilities (List[AdapterCapability]): The capabilities the adapter has.
    """

    ID_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(description="The adapter's id, in kebab-case.")
    name: str = Field(description="The display name of the tool.")
    scopes: List[AiToolScope] = Field(description="The installation scopes the adapter supports.")
    capabilities: List[AdapterCapability] = Field(default=[], description="The capabilities the adapter has.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a kebab-case string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SEAdapterDescriptionInvalidId: If the value is not a kebab-case string.
        """
        if not isinstance(value, str) or not re.match(cls.ID_PATTERN, value.strip()):
            raise SEAdapterDescriptionInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a kebab-case string such as 'claude-code'.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEAdapterDescriptionInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEAdapterDescriptionInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("scopes", mode="before")
    def validate_scopes(cls, value: JsonValue) -> List[AiToolScope]:
        """Check that the scopes are a non-empty list of distinct scopes.

        Args:
            value (JsonValue): The raw scopes.

        Returns:
            List[AiToolScope]: The scopes.

        Raises:
            SEAdapterDescriptionInvalidScopes: If the value is not a non-empty list of distinct scopes.
        """
        valid = {scope.value for scope in AiToolScope}
        if not isinstance(value, (list, tuple)) or not value:
            raise SEAdapterDescriptionInvalidScopes(
                f"Invalid scopes: {value!r}.",
                "Must be a non-empty list of scopes.",
            )
        scopes: List[AiToolScope] = []
        for item in value:
            if isinstance(item, AiToolScope):
                scope = item
            elif isinstance(item, str) and item in valid:
                scope = AiToolScope(item)
            else:
                raise SEAdapterDescriptionInvalidScopes(
                    f"Invalid scopes: {value!r}.",
                    f"Must hold only {', '.join(sorted(valid))}.",
                )
            if scope in scopes:
                raise SEAdapterDescriptionInvalidScopes(
                    f"Invalid scopes: {value!r}.",
                    "Must hold each scope once.",
                )
            scopes.append(scope)
        return scopes

    @field_validator("capabilities", mode="before")
    def validate_capabilities(cls, value: JsonValue) -> List[AdapterCapability]:
        """Check that the capabilities are a list of distinct capabilities.

        Args:
            value (JsonValue): The raw capabilities.

        Returns:
            List[AdapterCapability]: The capabilities, empty if none.

        Raises:
            SEAdapterDescriptionInvalidCapabilities: If the value is not a list of distinct capabilities.
        """
        if value is None:
            return []
        valid = {capability.value for capability in AdapterCapability}
        if not isinstance(value, (list, tuple)):
            raise SEAdapterDescriptionInvalidCapabilities(
                f"Invalid capabilities: {value!r}.",
                "Must be a list of capabilities.",
            )
        capabilities: List[AdapterCapability] = []
        for item in value:
            if isinstance(item, AdapterCapability):
                capability = item
            elif isinstance(item, str) and item in valid:
                capability = AdapterCapability(item)
            else:
                raise SEAdapterDescriptionInvalidCapabilities(
                    f"Invalid capabilities: {value!r}.",
                    f"Must hold only {', '.join(sorted(valid))}.",
                )
            if capability in capabilities:
                raise SEAdapterDescriptionInvalidCapabilities(
                    f"Invalid capabilities: {value!r}.",
                    "Must hold each capability once.",
                )
            capabilities.append(capability)
        return capabilities
