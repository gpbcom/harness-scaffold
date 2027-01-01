from __future__ import annotations

# Standard library imports
import sys
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.count.exception import SEInvalidCountEntryException
from hscaffold.model.core.entry.value.exception import SEInvalidJsonEntryException
from hscaffold.model.core.entry.value.value import JsonEntry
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
        result (Optional[List[JsonEntry]]): The entries of the structured result, when one was asked.
        tokens (Optional[List[CountEntry]]): The tokens used per model, or None when not known.
        rate_limited (bool): Whether the tool ended on a rate-limit answer.
        cost_usd (Optional[float]): The cost the tool reported, in US dollars, or None when not known.
        tool_calls (Optional[List[CountEntry]]): The count of tool calls by agent tool, or None when not known.
        refusals (Optional[List[HookRefusal]]): Each hook refusal, or None when not known.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    COST_USD_MIN: ClassVar[float] = 0.0

    text: str = Field(default="", description="The text the agent answered with.")
    result: Optional[List[JsonEntry]] = Field(default=None, description="The structured result, when one was asked.")
    tokens: Optional[List[CountEntry]] = Field(
        default=None, description="The tokens used per model, or None when not known."
    )
    rate_limited: bool = Field(default=False, description="Whether the tool ended on a rate-limit answer.")
    cost_usd: Optional[float] = Field(
        default=None, description="The cost the tool reported, in US dollars, or None when not known."
    )
    tool_calls: Optional[List[CountEntry]] = Field(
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
    def validate_result(cls, value: Optional[Union[JsonValue, List[JsonEntry]]]) -> Optional[List[JsonEntry]]:
        """Read the result from a mapping or from a list of entries, or keep None.

        Args:
            value (Optional[Union[JsonValue, List[JsonEntry]]]): The raw result.

        Returns:
            Optional[List[JsonEntry]]: The entries, in their order.

        Raises:
            SEAgentOutputInvalidResult: If the value is no mapping or list, holds an invalid entry or names a
                key twice.
        """
        if value is None:
            return None
        refusal = SEAgentOutputInvalidResult(
            f"Invalid result: {value!r}.",  # noqa: E501
            "Must map non-empty string keys, each once, to JSON values.",
        )
        items: List[Union[JsonValue, JsonEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "value": item} for key, item in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            entries = [JsonEntry.model_validate(item) for item in items]
        except (SEInvalidJsonEntryException, ValidationError) as error:
            raise refusal from error
        if len({entry.key for entry in entries}) != len(entries):
            raise refusal
        return entries

    @field_validator("tokens", mode="before")
    def validate_tokens(cls, value: Optional[Union[JsonValue, List[CountEntry]]]) -> Optional[List[CountEntry]]:
        """Read the tokens from a mapping of model name to count or from a list of entries, or keep None.

        Args:
            value (Optional[Union[JsonValue, List[CountEntry]]]): The raw tokens.

        Returns:
            Optional[List[CountEntry]]: The tokens, with stripped model names.

        Raises:
            SEAgentOutputInvalidTokens: If the value is no mapping or list, holds an invalid count or names a
                model twice.
        """
        if value is None:
            return None
        refusal = SEAgentOutputInvalidTokens(
            f"Invalid tokens: {value!r}.",  # noqa: E501
            "Must map non-empty model names, each once, to integers of at least 0.",
        )
        items: List[Union[JsonValue, CountEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "count": count} for key, count in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            read = [CountEntry.model_validate(item) for item in items]
            entries = [CountEntry(key=entry.key.strip(), count=entry.count) for entry in read]
        except (SEInvalidCountEntryException, ValidationError) as error:
            raise refusal from error
        if len({entry.key for entry in entries}) != len(entries):
            raise refusal
        return entries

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
    def validate_tool_calls(cls, value: Optional[Union[JsonValue, List[CountEntry]]]) -> Optional[List[CountEntry]]:
        """Read the tool calls from a mapping of agent tool to count or from a list of entries, or keep None.

        Args:
            value (Optional[Union[JsonValue, List[CountEntry]]]): The raw tool calls.

        Returns:
            Optional[List[CountEntry]]: The tool calls, with stripped tool names.

        Raises:
            SEAgentOutputInvalidToolCalls: If the value is no mapping or list, holds an invalid count, names
                something that is no agent tool or names a tool twice.
        """
        if value is None:
            return None
        tools = [tool.value for tool in AgentTool]
        refusal = SEAgentOutputInvalidToolCalls(
            f"Invalid tool_calls: {value!r}.",  # noqa: E501
            f"Must map {', '.join(tools)}, each once, to integers of at least 0.",
        )
        items: List[Union[JsonValue, CountEntry]] = []
        if isinstance(value, dict):
            items.extend({"key": key, "count": count} for key, count in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise refusal
        try:
            read = [CountEntry.model_validate(item) for item in items]
            entries = [CountEntry(key=entry.key.strip(), count=entry.count) for entry in read]
        except (SEInvalidCountEntryException, ValidationError) as error:
            raise refusal from error
        names = {entry.key for entry in entries}
        if len(names) != len(entries) or not names.issubset(tools):
            raise refusal
        return entries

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

    @field_serializer("result")
    def serialize_result(self, result: Optional[List[JsonEntry]]) -> Optional[Dict[str, JsonValue]]:
        """Write the result back as a mapping.

        Args:
            result (Optional[List[JsonEntry]]): The entries of the result.

        Returns:
            Optional[Dict[str, JsonValue]]: The value of each key, in the list's order, or None.
        """
        return None if result is None else {entry.key: entry.value for entry in result}

    @field_serializer("tokens")
    def serialize_tokens(self, tokens: Optional[List[CountEntry]]) -> Optional[Dict[str, int]]:
        """Write the tokens back as the mapping of model name to count.

        Args:
            tokens (Optional[List[CountEntry]]): The tokens per model.

        Returns:
            Optional[Dict[str, int]]: The count of each model, in the list's order, or None.
        """
        return None if tokens is None else {entry.key: entry.count for entry in tokens}

    @field_serializer("tool_calls")
    def serialize_tool_calls(self, tool_calls: Optional[List[CountEntry]]) -> Optional[Dict[str, int]]:
        """Write the tool calls back as the mapping of tool name to count.

        Args:
            tool_calls (Optional[List[CountEntry]]): The calls per tool.

        Returns:
            Optional[Dict[str, int]]: The count of each tool, in the list's order, or None.
        """
        return None if tool_calls is None else {entry.key: entry.count for entry in tool_calls}
