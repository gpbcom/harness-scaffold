from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.hook.wiring.exception import (
    SEHookWiringInvalidEvent,
    SEHookWiringInvalidMatcher,
)


class HookWiring(BaseModel):
    """The event an AI tool hook is wired to, and what narrows it.

    Attributes:
        event (str): The name of the hook event, in the tool's own words.
        matcher (Optional[str]): What narrows the event, or ``None`` for every occurrence.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    event: str = Field(description="The name of the hook event, in the tool's own words.")
    matcher: Optional[str] = Field(default=None, description="What narrows the event, or None for every occurrence.")

    @field_validator("event", mode="before")
    def validate_event(cls, value: JsonValue) -> str:
        """Check that the event is a non-empty string.

        Args:
            value (JsonValue): The raw event.

        Returns:
            str: The stripped event.

        Raises:
            SEHookWiringInvalidEvent: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEHookWiringInvalidEvent(
                f"Invalid event: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("matcher", mode="before")
    def validate_matcher(cls, value: JsonValue) -> Optional[str]:
        """Check that the matcher is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw matcher.

        Returns:
            Optional[str]: The stripped matcher, or ``None``.

        Raises:
            SEHookWiringInvalidMatcher: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEHookWiringInvalidMatcher(
                f"Invalid matcher: {value!r}.",
                "Must be None or a non-empty string.",
            )
        return value.strip()
