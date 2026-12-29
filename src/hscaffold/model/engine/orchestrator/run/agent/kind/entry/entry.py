from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.exception import (
    SEAgentKindEntryInvalidTier,
    SEAgentKindEntryInvalidTimeout,
    SEAgentKindEntryInvalidTools,
)
from hscaffold.model.engine.orchestrator.run.agent.kind.enums import AgentToolSet
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier


class AgentKindEntry(BaseModel):
    """The entry of one agent kind: its tier, its tools and its time limit.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case keys.
        TIMEOUT_S_MIN (ClassVar[int]): The shortest time limit of a run, in seconds.
        tier (AgentTier): The capability tier of the runs.
        tools (AgentToolSet): The set of tools of the runs.
        timeout_s (int): The time limit of a run, in seconds.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    TIMEOUT_S_MIN: ClassVar[int] = 1

    tier: AgentTier = Field(description="The capability tier of the runs.")
    tools: AgentToolSet = Field(description="The set of tools of the runs.")
    timeout_s: int = Field(description="The time limit of a run, in seconds.")

    @field_validator("tier", mode="before")
    def validate_tier(cls, value: JsonValue) -> AgentTier:
        """Check that the tier is a known one.

        Args:
            value (JsonValue): The raw tier, or an ``AgentTier``.

        Returns:
            AgentTier: The tier.

        Raises:
            SEAgentKindEntryInvalidTier: If the value is no tier.
        """
        if isinstance(value, str) and value.strip() in [tier.value for tier in AgentTier]:
            return AgentTier(value.strip())
        raise SEAgentKindEntryInvalidTier(
            f"Invalid tier: {value!r}.",  # noqa: E501
            f"Must be one of {', '.join(tier.value for tier in AgentTier)}.",
        )

    @field_validator("tools", mode="before")
    def validate_tools(cls, value: JsonValue) -> AgentToolSet:
        """Check that the tool set is a known one.

        Args:
            value (JsonValue): The raw tool set, or an ``AgentToolSet``.

        Returns:
            AgentToolSet: The tool set.

        Raises:
            SEAgentKindEntryInvalidTools: If the value is no tool set.
        """
        if isinstance(value, str) and value.strip() in [tool_set.value for tool_set in AgentToolSet]:
            return AgentToolSet(value.strip())
        raise SEAgentKindEntryInvalidTools(
            f"Invalid tools: {value!r}.",  # noqa: E501
            f"Must be one of {', '.join(tool_set.value for tool_set in AgentToolSet)}.",
        )

    @field_validator("timeout_s", mode="before")
    def validate_timeout_s(cls, value: JsonValue) -> int:
        """Check that the time limit is an integer of at least the shortest one.

        Args:
            value (JsonValue): The raw time limit.

        Returns:
            int: The time limit, in seconds.

        Raises:
            SEAgentKindEntryInvalidTimeout: If the value is a bool, no integer or too small.
        """
        if not isinstance(value, int) or isinstance(value, bool) or value < AgentKindEntry.TIMEOUT_S_MIN:
            raise SEAgentKindEntryInvalidTimeout(
                f"Invalid timeout_s: {value!r}.",  # noqa: E501
                f"Must be an integer of at least {AgentKindEntry.TIMEOUT_S_MIN}.",
            )
        return value
