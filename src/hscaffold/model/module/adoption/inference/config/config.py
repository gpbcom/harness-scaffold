from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.adoption.inference.config.exception import (
    SEInferenceConfigInvalidAiTool,
    SEInferenceConfigInvalidEnabled,
    SEInferenceConfigInvalidTimeoutS,
)


class InferenceConfig(BaseModel):
    """The settings of the step that infers the code conventions with an agent (UC-F2-05).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        AI_TOOL_PATTERN (ClassVar[str]): The kebab-case pattern an AI tool's name matches in full.
        TIMEOUT_S_MIN (ClassVar[int]): The shortest timeout, in seconds.
        DEFAULT_TIMEOUT_S (ClassVar[int]): The timeout when none is given, in seconds.
        enabled (bool): Whether the conventions are inferred.
        ai_tool (Optional[str]): The AI tool that infers them, ``None`` when none is named.
        timeout_s (int): How long the agent may run, in seconds.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    AI_TOOL_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"
    TIMEOUT_S_MIN: ClassVar[int] = 1
    DEFAULT_TIMEOUT_S: ClassVar[int] = 1800

    enabled: bool = Field(default=True, description="Whether the conventions are inferred.")
    ai_tool: Optional[str] = Field(default=None, description="The AI tool that infers the conventions.")
    timeout_s: int = Field(default=DEFAULT_TIMEOUT_S, description="How long the agent may run, in seconds.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("enabled", mode="before")
    def validate_enabled(cls, value: JsonValue) -> bool:
        """Check that ``enabled`` is a boolean, and default ``None`` to ``True``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEInferenceConfigInvalidEnabled: If the value is no boolean.
        """
        if value is None:
            return True
        if not isinstance(value, bool):
            raise SEInferenceConfigInvalidEnabled(f"Invalid enabled: {value!r}.", "Must be true or false.")
        return value

    @field_validator("ai_tool", mode="before")
    def validate_ai_tool(cls, value: JsonValue) -> Optional[str]:
        """Check that ``ai-tool`` is a kebab-case name, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped name.

        Raises:
            SEInferenceConfigInvalidAiTool: If the value is no string or does not match ``AI_TOOL_PATTERN``.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not re.fullmatch(cls.AI_TOOL_PATTERN, value.strip()):
            raise SEInferenceConfigInvalidAiTool(f"Invalid ai-tool: {value!r}.", "Must be a kebab-case name or None.")
        return value.strip()

    @field_validator("timeout_s", mode="before")
    def validate_timeout_s(cls, value: JsonValue) -> int:
        """Check that ``timeout-s`` is an integer of at least ``TIMEOUT_S_MIN``, and default ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The timeout in seconds.

        Raises:
            SEInferenceConfigInvalidTimeoutS: If the value is no integer or is too small.
        """
        if value is None:
            return cls.DEFAULT_TIMEOUT_S
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TIMEOUT_S_MIN:
            raise SEInferenceConfigInvalidTimeoutS(
                f"Invalid timeout-s: {value!r}.", f"Must be an integer of at least {cls.TIMEOUT_S_MIN}."
            )
        return value
