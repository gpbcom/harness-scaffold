from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.timing.step.exception import (
    SEAgentStepInvalidAgent,
    SEAgentStepInvalidCallId,
    SEAgentStepInvalidModel,
    SEAgentStepInvalidProvider,
    SEAgentStepInvalidReasoning,
    SEAgentStepInvalidTask,
    SEAgentStepInvalidTurns,
)


class AgentStep(BaseModel):
    """What one agent call of a ticket run ran on: its provider, model, reasoning level and turns (REQ-T06-18).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        call_id (str): The id of the call.
        task (str): The id of the task the call worked on.
        agent (str): The kind of the agent, such as ``implementer``.
        provider (Optional[str]): The id of the provider, or ``None`` when not known.
        model (Optional[str]): The name of the model, or ``None`` when not known.
        reasoning (Optional[str]): The reasoning level, or ``None`` when not known.
        turns (Optional[int]): The turns used, or ``None`` when not known.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    call_id: str = Field(description="The id of the call.")
    task: str = Field(description="The id of the task the call worked on.")
    agent: str = Field(description="The kind of the agent, such as implementer.")
    provider: Optional[str] = Field(default=None, description="The id of the provider, or None when not known.")
    model: Optional[str] = Field(default=None, description="The name of the model, or None when not known.")
    reasoning: Optional[str] = Field(default=None, description="The reasoning level, or None when not known.")
    turns: Optional[int] = Field(default=None, description="The turns used, or None when not known.")

    @field_validator("call_id", mode="before")
    def validate_call_id(cls, value: JsonValue) -> str:
        """Check that ``call_id`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SEAgentStepInvalidCallId: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentStepInvalidCallId(f"Invalid call-id: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("task", mode="before")
    def validate_task(cls, value: JsonValue) -> str:
        """Check that ``task`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped task id.

        Raises:
            SEAgentStepInvalidTask: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentStepInvalidTask(f"Invalid task: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("agent", mode="before")
    def validate_agent(cls, value: JsonValue) -> str:
        """Check that ``agent`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped agent kind.

        Raises:
            SEAgentStepInvalidAgent: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentStepInvalidAgent(f"Invalid agent: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("provider", mode="before")
    def validate_provider(cls, value: JsonValue) -> Optional[str]:
        """Check that ``provider`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped provider id, or ``None``.

        Raises:
            SEAgentStepInvalidProvider: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentStepInvalidProvider(f"Invalid provider: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("model", mode="before")
    def validate_model(cls, value: JsonValue) -> Optional[str]:
        """Check that ``model`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped model name, or ``None``.

        Raises:
            SEAgentStepInvalidModel: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentStepInvalidModel(f"Invalid model: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("reasoning", mode="before")
    def validate_reasoning(cls, value: JsonValue) -> Optional[str]:
        """Check that ``reasoning`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped reasoning level, or ``None``.

        Raises:
            SEAgentStepInvalidReasoning: If the value is no string or is empty.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentStepInvalidReasoning(f"Invalid reasoning: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("turns", mode="before")
    def validate_turns(cls, value: JsonValue) -> Optional[int]:
        """Check that ``turns`` is an integer of at least 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The turns, or ``None``.

        Raises:
            SEAgentStepInvalidTurns: If the value is no integer, is a boolean or is negative.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEAgentStepInvalidTurns(f"Invalid turns: {value!r}.", "Must be an integer of at least 0.")
        return value
