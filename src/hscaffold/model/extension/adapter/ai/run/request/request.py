from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.exception import (
    SEAgentRequestInvalidAgentKind,
    SEAgentRequestInvalidMaxTurns,
    SEAgentRequestInvalidPrompt,
    SEAgentRequestInvalidReasoning,
    SEAgentRequestInvalidSandbox,
    SEAgentRequestInvalidSettingsFile,
    SEAgentRequestInvalidTaskId,
    SEAgentRequestInvalidTier,
    SEAgentRequestInvalidTimeout,
    SEAgentRequestInvalidTools,
    SEAgentRequestInvalidWorktree,
)
from hscaffold.model.extension.adapter.ai.run.sandbox.exception import SEInvalidSandboxPolicyException
from hscaffold.model.extension.adapter.ai.run.sandbox.sandbox import SandboxPolicy
from hscaffold.model.extension.catalog.enums import ReasoningLevel


class AgentRequest(BaseModel):
    """What the engine asks an AI tool to do in one headless run.

    Attributes:
        TIMEOUT_S_MIN (ClassVar[int]): The smallest timeout, in seconds.
        TURNS_MIN (ClassVar[int]): The smallest number of turns.
        task_id (str): The identifier of the task the run is for.
        agent_kind (Optional[AgentKind]): The agent kind the run is for, or None when not named.
        tier (AgentTier): The capability tier asked for.
        prompt (str): The instruction given to the agent.
        tools (List[AgentTool]): The tools the agent may use, named the same for every AI coding tool.
        worktree (str): The folder the agent works in.
        timeout_s (int): The time the run may take, in seconds.
        reasoning (Optional[ReasoningLevel]): The level of reasoning asked for, or None for the tool's default.
        max_turns (Optional[int]): The most turns the run may take, or None for no limit.
        settings_file (Optional[str]): The settings file the tool is started with, the CI one in CI, or None for the
            tool's own.
        sandbox (Optional[SandboxPolicy]): The sandbox of a writing run, or None when the caller names none.

    Notes:
        - Only the subset of I-T06-01 that I-T05-01 pins is built now.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    TIMEOUT_S_MIN: ClassVar[int] = 1
    TURNS_MIN: ClassVar[int] = 1

    task_id: str = Field(description="The identifier of the task the run is for.")
    agent_kind: Optional[AgentKind] = Field(
        default=None, description="The agent kind the run is for, or None when not named."
    )
    tier: AgentTier = Field(description="The capability tier asked for.")
    prompt: str = Field(description="The instruction given to the agent.")
    tools: List[AgentTool] = Field(
        default_factory=list, description="The tools the agent may use, named the same for every AI coding tool."
    )
    worktree: str = Field(description="The folder the agent works in.")
    timeout_s: int = Field(description="The time the run may take, in seconds.")
    reasoning: Optional[ReasoningLevel] = Field(
        default=None, description="The level of reasoning asked for, or None for the tool's default."
    )
    max_turns: Optional[int] = Field(default=None, description="The most turns the run may take, or None for no limit.")
    settings_file: Optional[str] = Field(
        default=None,
        description="The settings file the tool is started with, the CI one in CI, or None for the tool's own.",
    )
    sandbox: Optional[SandboxPolicy] = Field(
        default=None, description="The sandbox of a writing run, None when the caller names none."
    )

    @field_validator("task_id", mode="before")
    def validate_task_id(cls, value: JsonValue) -> str:
        """Check that the task id is a non-empty string.

        Args:
            value (JsonValue): The raw task id.

        Returns:
            str: The stripped task id.

        Raises:
            SEAgentRequestInvalidTaskId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEAgentRequestInvalidTaskId(
                f"Invalid task_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("agent_kind", mode="before")
    def validate_agent_kind(cls, value: Optional[JsonValue]) -> Optional[AgentKind]:
        """Check that the agent kind is an ``AgentKind``, its string value or None.

        Args:
            value (Optional[JsonValue]): The raw agent kind.

        Returns:
            Optional[AgentKind]: The agent kind, or None.

        Raises:
            SEAgentRequestInvalidAgentKind: If the value is not an agent kind.
        """
        if value is None or isinstance(value, AgentKind):
            return value
        if isinstance(value, str) and value in {kind.value for kind in AgentKind}:
            return AgentKind(value)
        raise SEAgentRequestInvalidAgentKind(
            f"Invalid agent_kind: {value!r}.",
            f"Must be one of {', '.join(kind.value for kind in AgentKind)}.",
        )

    @field_validator("tier", mode="before")
    def validate_tier(cls, value: JsonValue) -> AgentTier:
        """Check that the tier is an ``AgentTier`` or its string value.

        Args:
            value (JsonValue): The raw tier.

        Returns:
            AgentTier: The tier.

        Raises:
            SEAgentRequestInvalidTier: If the value is not a tier.
        """
        if isinstance(value, AgentTier):
            return value
        if isinstance(value, str) and value in {tier.value for tier in AgentTier}:
            return AgentTier(value)
        raise SEAgentRequestInvalidTier(
            f"Invalid tier: {value!r}.",
            f"Must be one of {', '.join(tier.value for tier in AgentTier)}.",
        )

    @field_validator("prompt", mode="before")
    def validate_prompt(cls, value: JsonValue) -> str:
        """Check that the prompt is a non-empty string.

        Args:
            value (JsonValue): The raw prompt.

        Returns:
            str: The stripped prompt.

        Raises:
            SEAgentRequestInvalidPrompt: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEAgentRequestInvalidPrompt(
                f"Invalid prompt: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("tools", mode="before")
    def validate_tools(cls, value: Optional[JsonValue]) -> List[AgentTool]:
        """Check that the tools are a list of distinct ``AgentTool`` members or their values.

        Args:
            value (Optional[JsonValue]): The raw tools.

        Returns:
            List[AgentTool]: The tools.

        Raises:
            SEAgentRequestInvalidTools: If the value is not such a list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEAgentRequestInvalidTools(
                f"Invalid tools: {value!r}.",
                "Must be a list of tools.",
            )
        names = {tool.value for tool in AgentTool}
        tools: List[AgentTool] = []
        for item in value:
            if isinstance(item, AgentTool):
                tools.append(item)
            elif isinstance(item, str) and item in names:
                tools.append(AgentTool(item))
            else:
                raise SEAgentRequestInvalidTools(
                    f"Invalid tools: {value!r}.",
                    f"Must hold only {', '.join(sorted(names))}.",
                )
        if len(set(tools)) != len(tools):
            raise SEAgentRequestInvalidTools(
                f"Invalid tools: {value!r}.",
                "Must hold each tool once.",
            )
        return tools

    @field_validator("worktree", mode="before")
    def validate_worktree(cls, value: JsonValue) -> str:
        """Check that the worktree is a non-empty string.

        Args:
            value (JsonValue): The raw worktree.

        Returns:
            str: The stripped worktree.

        Raises:
            SEAgentRequestInvalidWorktree: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEAgentRequestInvalidWorktree(
                f"Invalid worktree: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("timeout_s", mode="before")
    def validate_timeout_s(cls, value: JsonValue) -> int:
        """Check that the timeout is an integer of at least ``TIMEOUT_S_MIN``.

        Args:
            value (JsonValue): The raw timeout.

        Returns:
            int: The timeout, in seconds.

        Raises:
            SEAgentRequestInvalidTimeout: If the value is not such an integer.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TIMEOUT_S_MIN:
            raise SEAgentRequestInvalidTimeout(
                f"Invalid timeout_s: {value!r}.",
                f"Must be an integer of at least {cls.TIMEOUT_S_MIN}.",
            )
        return value

    @field_validator("reasoning", mode="before")
    def validate_reasoning(cls, value: Optional[JsonValue]) -> Optional[ReasoningLevel]:
        """Check that the reasoning is a ``ReasoningLevel``, its string value or None.

        Args:
            value (Optional[JsonValue]): The raw reasoning.

        Returns:
            Optional[ReasoningLevel]: The reasoning level, or None.

        Raises:
            SEAgentRequestInvalidReasoning: If the value is not a reasoning level.
        """
        if value is None or isinstance(value, ReasoningLevel):
            return value
        if isinstance(value, str) and value in {level.value for level in ReasoningLevel}:
            return ReasoningLevel(value)
        raise SEAgentRequestInvalidReasoning(
            f"Invalid reasoning: {value!r}.",
            f"Must be one of {', '.join(level.value for level in ReasoningLevel)}.",
        )

    @field_validator("max_turns", mode="before")
    def validate_max_turns(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the turn limit is an integer of at least ``TURNS_MIN`` or None.

        Args:
            value (Optional[JsonValue]): The raw turn limit.

        Returns:
            Optional[int]: The turn limit, or None.

        Raises:
            SEAgentRequestInvalidMaxTurns: If the value is not such an integer.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.TURNS_MIN:
            raise SEAgentRequestInvalidMaxTurns(
                f"Invalid max_turns: {value!r}.",
                f"Must be an integer of at least {cls.TURNS_MIN}.",
            )
        return value

    @field_validator("settings_file", mode="before")
    def validate_settings_file(cls, value: JsonValue) -> Optional[str]:
        """Check that the settings file is a non-empty string or None.

        Args:
            value (JsonValue): The raw settings file.

        Returns:
            Optional[str]: The stripped settings file, or None.

        Raises:
            SEAgentRequestInvalidSettingsFile: If the value is neither None nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEAgentRequestInvalidSettingsFile(
                f"Invalid settings_file: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("sandbox", mode="before")
    def validate_sandbox(cls, value: Union[JsonValue, SandboxPolicy]) -> Optional[SandboxPolicy]:
        """Check that the sandbox is a ``SandboxPolicy``, a mapping of one or None.

        Args:
            value (Union[JsonValue, SandboxPolicy]): The raw sandbox.

        Returns:
            Optional[SandboxPolicy]: The sandbox, or None.

        Raises:
            SEAgentRequestInvalidSandbox: If the value is not a sandbox policy.
        """
        if value is None or isinstance(value, SandboxPolicy):
            return value
        if isinstance(value, dict):
            try:
                return SandboxPolicy.model_validate(value)
            except (SEInvalidSandboxPolicyException, ValidationError) as error:
                raise SEAgentRequestInvalidSandbox(
                    f"Invalid sandbox: {value!r}.",
                    "Must be a sandbox policy of hosts and required.",
                ) from error
        raise SEAgentRequestInvalidSandbox(
            f"Invalid sandbox: {value!r}.",
            "Must be a sandbox policy of hosts and required.",
        )
