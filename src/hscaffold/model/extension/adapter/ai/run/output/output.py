from __future__ import annotations

# Standard library imports
import sys
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.output.exception import (
    SEAgentOutputInvalidCostUsd,
    SEAgentOutputInvalidRateLimited,
    SEAgentOutputInvalidRefusals,
    SEAgentOutputInvalidResult,
    SEAgentOutputInvalidText,
    SEAgentOutputInvalidTokens,
    SEAgentOutputInvalidToolCalls,
)
from hscaffold.model.extension.adapter.ai.run.refusal.exception import SEInvalidHookRefusalException
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal


class AgentOutput(BaseModel):
    """What an AI tool produced in one headless run.

    Attributes:
        COST_USD_MIN (ClassVar[float]): The smallest cost, in US dollars.
        text (str): The text the agent answered with.
        result (Optional[Dict[str, JsonValue]]): The structured result, when one was asked.
        tokens (Optional[Dict[str, int]]): The tokens used per model, or None when not known.
        rate_limited (bool): Whether the tool ended on a rate-limit answer.
        cost_usd (Optional[float]): The cost the tool reported, in US dollars, or None when not known.
        tool_calls (Optional[Dict[str, int]]): The count of tool calls by agent tool, or None when not known.
        refusals (Optional[List[HookRefusal]]): Each hook refusal, or None when not known.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    COST_USD_MIN: ClassVar[float] = 0.0

    text: str = Field(default="", description="The text the agent answered with.")
    result: Optional[Dict[str, JsonValue]] = Field(
        default=None, description="The structured result, when one was asked."
    )
    tokens: Optional[Dict[str, int]] = Field(
        default=None, description="The tokens used per model, or None when not known."
    )
    rate_limited: bool = Field(default=False, description="Whether the tool ended on a rate-limit answer.")
    cost_usd: Optional[float] = Field(
        default=None, description="The cost the tool reported, in US dollars, or None when not known."
    )
    tool_calls: Optional[Dict[str, int]] = Field(
        default=None, description="The count of tool calls by agent tool, or None when not known."
    )
    refusals: Optional[List[HookRefusal]] = Field(
        default=None, description="Each hook refusal, or None when not known."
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

    @field_validator("rate_limited", mode="before")
    def validate_rate_limited(cls, value: Optional[JsonValue]) -> bool:
        """Check that the rate-limit mark is a boolean, or None for not rate limited.

        Args:
            value (Optional[JsonValue]): The raw mark.

        Returns:
            bool: The mark.

        Raises:
            SEAgentOutputInvalidRateLimited: If the value is neither None nor a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEAgentOutputInvalidRateLimited(
                f"Invalid rate_limited: {value!r}.",
                "Must be a boolean.",
            )
        return value

    @field_validator("cost_usd", mode="before")
    def validate_cost_usd(cls, value: Optional[JsonValue]) -> Optional[float]:
        """Check that the cost is a finite number of at least ``COST_USD_MIN``, or None.

        Args:
            value (Optional[JsonValue]): The raw cost.

        Returns:
            Optional[float]: The cost, in US dollars, or None.

        Raises:
            SEAgentOutputInvalidCostUsd: If the value is neither None nor such a number.
        """
        if value is None:
            return None
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not cls.COST_USD_MIN <= value <= sys.float_info.max
        ):
            raise SEAgentOutputInvalidCostUsd(
                f"Invalid cost_usd: {value!r}.",
                f"Must be a finite number of at least {cls.COST_USD_MIN}.",
            )
        return float(value)

    @field_validator("tool_calls", mode="before")
    def validate_tool_calls(cls, value: Optional[JsonValue]) -> Optional[Dict[str, int]]:
        """Check that the tool calls map agent tools to non-negative integers, or are None.

        Args:
            value (Optional[JsonValue]): The raw tool calls.

        Returns:
            Optional[Dict[str, int]]: The tool calls, with stripped keys.

        Raises:
            SEAgentOutputInvalidToolCalls: If the value is neither None nor such a dictionary.
        """
        if value is None:
            return None
        if not isinstance(value, dict):
            raise SEAgentOutputInvalidToolCalls(
                f"Invalid tool_calls: {value!r}.",
                "Must be a dictionary of agent tools to counts.",
            )
        tools = [tool.value for tool in AgentTool]
        tool_calls: Dict[str, int] = {}
        for key, count in value.items():
            if (
                not isinstance(key, str)
                or key.strip() not in tools
                or isinstance(count, bool)
                or not isinstance(count, int)
                or count < 0
            ):
                raise SEAgentOutputInvalidToolCalls(
                    f"Invalid tool_calls: {value!r}.",
                    f"Must map {', '.join(tools)} to integers of at least 0.",
                )
            tool_calls[key.strip()] = count
        return tool_calls

    @field_validator("refusals", mode="before")
    def validate_refusals(cls, value: Optional[Union[JsonValue, List[HookRefusal]]]) -> Optional[List[HookRefusal]]:
        """Check that the refusals are a list of hook refusals, or None.

        Args:
            value (Optional[Union[JsonValue, List[HookRefusal]]]): The raw refusals.

        Returns:
            Optional[List[HookRefusal]]: The refusals.

        Raises:
            SEAgentOutputInvalidRefusals: If the value is neither None nor such a list.
        """
        if value is None:
            return None
        if not isinstance(value, list):
            raise SEAgentOutputInvalidRefusals(
                f"Invalid refusals: {value!r}.",
                "Must be a list of hook refusals.",
            )
        try:
            return [HookRefusal.model_validate(item) for item in value]
        except (SEInvalidHookRefusalException, ValidationError) as error:
            raise SEAgentOutputInvalidRefusals(
                f"Invalid refusals: {value!r}.",
                "Must be a list of hook refusals.",
            ) from error
