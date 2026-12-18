from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolId, AiToolScope
from hscaffold.model.core.config.ai.tool.exception import SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope
from hscaffold.model.core.config.harness_section import HarnessSection


class AiToolConfig(HarnessSection):
    """One entry of the ``ai-tools`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``ai-tools``.
        id (AiToolId): The AI tool.
        scope (AiToolScope): Where its files are installed.
    """

    SECTION: ClassVar[str] = "ai-tools"

    id: AiToolId = Field(description="The AI tool.")
    scope: AiToolScope = Field(description="Where the files of the AI tool are installed.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> JsonValue:
        """Check that the id is one of the listed AI tools.

        Args:
            value (JsonValue): The raw id, or an ``AiToolId``.

        Returns:
            JsonValue: The id as an ``AiToolId``.

        Raises:
            SEAiToolConfigInvalidId: If the value is not a listed AI tool.
        """
        if isinstance(value, AiToolId):
            return value
        if isinstance(value, str):
            try:
                return AiToolId(value.strip())
            except ValueError:
                pass
        raise SEAiToolConfigInvalidId(
            f"Invalid ai-tools.id: {value!r}.",
            "Use one of: claude-code, codex, gemini, cursor. For any other tool, use agents-md.",
        )

    @field_validator("scope", mode="before")
    def validate_scope(cls, value: JsonValue) -> JsonValue:
        """Check that the scope is one of the listed scopes.

        Args:
            value (JsonValue): The raw scope, or an ``AiToolScope``.

        Returns:
            JsonValue: The scope as an ``AiToolScope``.

        Raises:
            SEAiToolConfigInvalidScope: If the value is not a listed scope.
        """
        if isinstance(value, AiToolScope):
            return value
        if isinstance(value, str):
            try:
                return AiToolScope(value.strip())
            except ValueError:
                pass
        raise SEAiToolConfigInvalidScope(
            f"Invalid ai-tools.scope: {value!r}.",
            "Use one of: project, global.",
        )
