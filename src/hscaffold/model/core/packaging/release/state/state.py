from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.packaging.release.state.exception import (
    SEChannelStateInvalidChannel,
    SEChannelStateInvalidState,
)


class ChannelState(BaseModel):
    """State of one channel of a release.

    Attributes:
        KEBAB_CASE (ClassVar[re.Pattern[str]]): Pattern of a kebab-case word.
        model_config (ClassVar[ConfigDict]): Unknown keys are refused and the model cannot be changed.
        channel (str): The channel.
        state (str): What the run did with it.
    """

    KEBAB_CASE: ClassVar[re.Pattern[str]] = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
    model_config: ClassVar[ConfigDict] = ConfigDict(extra="forbid", frozen=True)

    channel: str = Field(description="The channel of the release.")
    state: str = Field(description="What the run did with the channel.")

    @field_validator("channel", mode="before")
    def validate_channel(cls, value: JsonValue) -> str:
        """Check that the channel is a kebab-case word.

        Args:
            value (JsonValue): The raw channel.

        Returns:
            str: The channel, stripped.

        Raises:
            SEChannelStateInvalidChannel: If the value is not a kebab-case word.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.KEBAB_CASE.fullmatch(text):
                return text
        raise SEChannelStateInvalidChannel(
            f"Invalid channel: {value!r}.",
            "Must be a kebab-case word, such as not-run.",
        )

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that the state is a kebab-case word.

        Args:
            value (JsonValue): The raw state.

        Returns:
            str: The state, stripped.

        Raises:
            SEChannelStateInvalidState: If the value is not a kebab-case word.
        """
        if isinstance(value, str):
            text = value.strip()
            if cls.KEBAB_CASE.fullmatch(text):
                return text
        raise SEChannelStateInvalidState(
            f"Invalid state: {value!r}.",
            "Must be a kebab-case word, such as not-run.",
        )
