from __future__ import annotations

# Standard library imports
from typing import Dict, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.run.output.exception import (
    SEAgentOutputInvalidResult,
    SEAgentOutputInvalidText,
    SEAgentOutputInvalidTokens,
)


class AgentOutput(BaseModel):
    """What an AI tool produced in one headless run.

    Attributes:
        text (str): The text the agent answered with.
        result (Optional[Dict[str, JsonValue]]): The structured result, when one was asked.
        tokens (Optional[Dict[str, int]]): The tokens used per model, or None when not known.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str = Field(default="", description="The text the agent answered with.")
    result: Optional[Dict[str, JsonValue]] = Field(
        default=None, description="The structured result, when one was asked."
    )
    tokens: Optional[Dict[str, int]] = Field(
        default=None, description="The tokens used per model, or None when not known."
    )

    @field_validator("text", mode="before")
    def validate_text(cls, value: Optional[JsonValue]) -> str:
        """Check that the text is a string, which may be empty.

        Args:
            value (Optional[JsonValue]): The raw text.

        Returns:
            str: The stripped text.

        Raises:
            SEAgentOutputInvalidText: If the value is not a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEAgentOutputInvalidText(
                f"Invalid text: {value!r}.",
                "Must be a string.",
            )
        return value.strip()

    @field_validator("result", mode="before")
    def validate_result(cls, value: Optional[JsonValue]) -> Optional[Dict[str, JsonValue]]:
        """Check that the result is a dictionary with string keys, or None.

        Args:
            value (Optional[JsonValue]): The raw result.

        Returns:
            Optional[Dict[str, JsonValue]]: The result.

        Raises:
            SEAgentOutputInvalidResult: If the value is neither None nor such a dictionary.
        """
        if value is None:
            return None
        if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
            raise SEAgentOutputInvalidResult(
                f"Invalid result: {value!r}.",
                "Must be a dictionary with string keys.",
            )
        return dict(value)

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: Optional[JsonValue]) -> Optional[Dict[str, int]]:
        """Check that the tokens map non-empty model names to non-negative integers, or are None.

        Args:
            value (Optional[JsonValue]): The raw tokens.

        Returns:
            Optional[Dict[str, int]]: The tokens, with stripped keys.

        Raises:
            SEAgentOutputInvalidTokens: If the value is neither None nor such a dictionary.
        """
        if value is None:
            return None
        if not isinstance(value, dict):
            raise SEAgentOutputInvalidTokens(
                f"Invalid tokens: {value!r}.",
                "Must be a dictionary of model names to counts.",
            )
        tokens: Dict[str, int] = {}
        for key, count in value.items():
            if (
                not isinstance(key, str)
                or not key.strip()
                or isinstance(count, bool)
                or not isinstance(count, int)
                or count < 0
            ):
                raise SEAgentOutputInvalidTokens(
                    f"Invalid tokens: {value!r}.",
                    "Must map non-empty model names to integers of at least 0.",
                )
            tokens[key.strip()] = count
        return tokens
