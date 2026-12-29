from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.mcp.answer.exception import (
    SEMcpAnswerInvalidResult,
    SEMcpAnswerInvalidTool,
    SEMcpAnswerInvalidUntrusted,
)
from hscaffold.model.module.mcp.answer.text.text import McpUntrustedText


class McpAnswer(BaseModel):
    """What a tool returns to the client.

    Attributes:
        TOOL_PATTERN (ClassVar[str]): The shape of a kebab-case tool name.
        tool (str): The name of the tool.
        result (Dict[str, JsonValue]): The output model's JSON dump by alias, each untrusted text replaced by null.
        untrusted (List[McpUntrustedText]): The texts from outside the engine, which this field marks untrusted.
    """

    TOOL_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    tool: str = Field(description="The kebab-case name of the tool.")
    result: Dict[str, JsonValue] = Field(
        description="The output model's JSON dump by alias, each untrusted text replaced by null."
    )
    untrusted: List[McpUntrustedText] = Field(
        default_factory=list, description="The texts from outside the engine, untrusted data."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> str:
        """Check that ``tool`` is a kebab-case name and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEMcpAnswerInvalidTool: If the value is no kebab-case name.
        """
        if not isinstance(value, str) or not fullmatch(cls.TOOL_PATTERN, value.strip()):
            raise SEMcpAnswerInvalidTool(
                f"Invalid tool: {value!r}.",  # noqa: E501
                "Must be a kebab-case name.",
            )
        return value.strip()

    @field_validator("result", mode="before")
    def validate_result(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that ``result`` is a dictionary.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, JsonValue]: The result.

        Raises:
            SEMcpAnswerInvalidResult: If the value is no dictionary.

        Notes:
            The message names the type only, so that no outside text reaches a log.
        """
        if not isinstance(value, dict):
            raise SEMcpAnswerInvalidResult(
                f"Invalid result: {type(value).__name__}.",  # noqa: E501
                "Must be a dictionary.",
            )
        return value

    @field_validator("untrusted", mode="before")
    def validate_untrusted(cls, value: JsonValue) -> List[McpUntrustedText]:
        """Check that ``untrusted`` is a list of untrusted texts and keep its order.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[McpUntrustedText]: The texts.

        Raises:
            SEMcpAnswerInvalidUntrusted: If the value is no list of untrusted texts.

        Notes:
            The message names the type only, so that no outside text reaches a log.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, (McpUntrustedText, dict)) for item in value):
            raise SEMcpAnswerInvalidUntrusted(
                f"Invalid untrusted: {type(value).__name__}.",  # noqa: E501
                "Must be a list of untrusted texts.",
            )
        return [McpUntrustedText.model_validate(item) for item in value]
