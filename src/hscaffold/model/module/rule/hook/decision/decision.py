from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.hook.decision.exception import (
    SEHookDecisionInvalidMessages,
    SEHookDecisionInvalidVerdict,
)
from hscaffold.model.module.rule.hook.enums import HookVerdict


class HookDecision(BaseModel):
    """The answer the engine gives a hook event.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        verdict (HookVerdict): Whether the tool goes on or is sent back.
        messages (List[str]): The lines or blocks printed to the tool.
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

    verdict: HookVerdict = Field(default=HookVerdict.ALLOW, description="Whether the tool goes on or is sent back.")
    messages: List[str] = Field(default_factory=list, description="The lines or blocks printed to the tool.")

    @field_validator("verdict", mode="before")
    def validate_verdict(cls, value: JsonValue) -> HookVerdict:
        """Check that the verdict is a known one.

        Args:
            value (JsonValue): The raw verdict.

        Returns:
            HookVerdict: The verdict, allow if None.

        Raises:
            SEHookDecisionInvalidVerdict: If the value is not valid.
        """
        if value is None:
            return HookVerdict.ALLOW
        if isinstance(value, HookVerdict):
            return value
        if not isinstance(value, str) or value not in {item.value for item in HookVerdict}:
            raise SEHookDecisionInvalidVerdict(
                f"Invalid verdict: {value!r}.", "Must be one of allow, refuse or report."
            )
        return HookVerdict(value)

    @field_validator("messages", mode="before")
    def validate_messages(cls, value: JsonValue) -> List[str]:
        """Check that the messages are a list of strings.

        Args:
            value (JsonValue): The raw messages.

        Returns:
            List[str]: The messages, empty if None.

        Raises:
            SEHookDecisionInvalidMessages: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) for item in value):
            raise SEHookDecisionInvalidMessages(f"Invalid messages: {value!r}.", "Must be a list of strings.")
        return [str(item) for item in value]
