from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.marketplace.layout.exception import (
    SEToolLayoutInvalidCatalogue,
    SEToolLayoutInvalidManifest,
    SEToolLayoutInvalidMcp,
    SEToolLayoutInvalidOnboarding,
    SEToolLayoutInvalidSkills,
    SEToolLayoutInvalidValidator,
)


class ToolLayout(BaseModel):
    """Where one AI coding tool expects the parts of a plugin.

    Attributes:
        SHELL_OPERATORS (ClassVar[FrozenSet[str]]): Characters a validator command may not hold.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        catalogue (str): Path of the marketplace catalogue, empty when the tool has none.
        manifest (str): Path of the plugin manifest.
        mcp (str): Path of the MCP servers file in the plugin.
        onboarding (str): Path of the onboarding skill the manifest names, empty when the tool has none.
        skills (str): Path of the skills folder.
        validator (str): Command line of the tool's own plugin check, empty when it has none.
    """

    SHELL_OPERATORS: ClassVar[FrozenSet[str]] = frozenset("|;&><")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    catalogue: str = Field(description="Path of the marketplace catalogue, empty when the tool has none.")
    manifest: str = Field(description="Path of the plugin manifest.")
    mcp: str = Field(description="Path of the MCP servers file in the plugin.")
    onboarding: str = Field(description="Path of the onboarding skill the manifest names, empty when there is none.")
    skills: str = Field(description="Path of the skills folder.")
    validator: str = Field(description="Command line of the plugin check of the tool, empty when it has none.")

    @field_validator("catalogue", mode="before")
    def validate_catalogue(cls, value: JsonValue) -> str:
        """Check that the catalogue is empty or a path inside the build.

        Args:
            value (JsonValue): The raw catalogue path.

        Returns:
            str: The catalogue path, stripped.

        Raises:
            SEToolLayoutInvalidCatalogue: If the value is not empty or a relative path without ``..``.
        """
        if isinstance(value, str):
            text = value.strip()
            if not text.startswith("/") and ".." not in text.split("/"):
                return text
        raise SEToolLayoutInvalidCatalogue(
            f"Invalid catalogue: {value!r}.",
            "Must be empty, or a relative path without a '..' part.",
        )

    @field_validator("manifest", mode="before")
    def validate_manifest(cls, value: JsonValue) -> str:
        """Check that the manifest path stays inside the plugin.

        Args:
            value (JsonValue): The raw manifest path.

        Returns:
            str: The manifest path, stripped.

        Raises:
            SEToolLayoutInvalidManifest: If the value is not a non-blank relative path without ``..``.
        """
        if isinstance(value, str):
            text = value.strip()
            if text and not text.startswith("/") and ".." not in text.split("/"):
                return text
        raise SEToolLayoutInvalidManifest(
            f"Invalid manifest: {value!r}.",
            "Must be a non-blank relative path without a '..' part.",
        )

    @field_validator("mcp", mode="before")
    def validate_mcp(cls, value: JsonValue) -> str:
        """Check that the MCP servers file stays inside the plugin.

        Args:
            value (JsonValue): The raw MCP servers path.

        Returns:
            str: The MCP servers path, stripped.

        Raises:
            SEToolLayoutInvalidMcp: If the value is not a non-blank relative path without ``..``.
        """
        if isinstance(value, str):
            text = value.strip()
            if text and not text.startswith("/") and ".." not in text.split("/"):
                return text
        raise SEToolLayoutInvalidMcp(
            f"Invalid mcp: {value!r}.", "Must be a non-blank relative path without a '..' part."
        )

    @field_validator("onboarding", mode="before")
    def validate_onboarding(cls, value: JsonValue) -> str:
        """Check that the onboarding skill is empty or a path inside the plugin.

        Args:
            value (JsonValue): The raw onboarding skill path.

        Returns:
            str: The onboarding skill path, stripped.

        Raises:
            SEToolLayoutInvalidOnboarding: If the value is not empty or a relative path without ``..``.
        """
        if isinstance(value, str):
            text = value.strip()
            if not text.startswith("/") and ".." not in text.split("/"):
                return text
        raise SEToolLayoutInvalidOnboarding(
            f"Invalid onboarding: {value!r}.", "Must be empty, or a relative path without a '..' part."
        )

    @field_validator("skills", mode="before")
    def validate_skills(cls, value: JsonValue) -> str:
        """Check that the skills path stays inside the plugin.

        Args:
            value (JsonValue): The raw skills path.

        Returns:
            str: The skills path, stripped.

        Raises:
            SEToolLayoutInvalidSkills: If the value is not a non-blank relative path without ``..``.
        """
        if isinstance(value, str):
            text = value.strip()
            if text and not text.startswith("/") and ".." not in text.split("/"):
                return text
        raise SEToolLayoutInvalidSkills(
            f"Invalid skills: {value!r}.",
            "Must be a non-blank relative path without a '..' part.",
        )

    @field_validator("validator", mode="before")
    def validate_validator(cls, value: JsonValue) -> str:
        """Check that the validator is empty or one command line.

        Args:
            value (JsonValue): The raw validator.

        Returns:
            str: The validator, stripped.

        Raises:
            SEToolLayoutInvalidValidator: If the value is not a string free of shell operators.
        """
        if isinstance(value, str):
            text = value.strip()
            if not cls.SHELL_OPERATORS.intersection(text):
                return text
        raise SEToolLayoutInvalidValidator(
            f"Invalid validator: {value!r}.",
            "Must be empty, or a command line without '|', ';', '&', '>' or '<'.",
        )
