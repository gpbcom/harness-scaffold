from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, FrozenSet, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.agent.definition.exception import (
    SEAgentDefinitionInvalidDescription,
    SEAgentDefinitionInvalidHandoff,
    SEAgentDefinitionInvalidInstructions,
    SEAgentDefinitionInvalidKind,
    SEAgentDefinitionInvalidTier,
    SEAgentDefinitionInvalidTools,
    SEAgentDefinitionWritingTools,
)
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool


class AgentDefinition(BaseModel):
    """One agent of the neutral agent pack, which every AI tool adapter renders (REQ-T05-15).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys in
            kebab-case (D38).
        USE_WHEN (ClassVar[str]): The words that open the sentence saying when to use the agent.
        DESCRIPTION_MAX (ClassVar[int]): The longest description, in characters.
        READ_ONLY_KINDS (ClassVar[FrozenSet[AgentKind]]): The kinds of agent that may only read.
        READING_TOOLS (ClassVar[FrozenSet[AgentTool]]): The tools that change nothing.
        kind (AgentKind): The kind of agent.
        description (str): What the agent does, then a sentence saying when to use it.
        tier (AgentTier): The capability tier the agent runs on (BR-F5-10).
        tools (List[AgentTool]): The neutral tools the agent may use.
        handoff (str): What the agent gives back.
        instructions (str): What the agent is told to do.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    USE_WHEN: ClassVar[str] = "Use when"
    DESCRIPTION_MAX: ClassVar[int] = 1536
    READ_ONLY_KINDS: ClassVar[FrozenSet[AgentKind]] = frozenset({AgentKind.PLANNER, AgentKind.REVIEWER})
    READING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.READ, AgentTool.SEARCH})

    kind: AgentKind = Field(description="The kind of agent.")
    description: str = Field(description="What the agent does, then a sentence saying when to use it.")
    tier: AgentTier = Field(description="The capability tier the agent runs on.")
    tools: List[AgentTool] = Field(default=[], description="The neutral tools the agent may use.")
    handoff: str = Field(description="What the agent gives back.")
    instructions: str = Field(description="What the agent is told to do.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> AgentKind:
        """Check that ``kind`` is an AgentKind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            AgentKind: The member.

        Raises:
            SEAgentDefinitionInvalidKind: If the value is no AgentKind.
        """
        allowed = [member.value for member in AgentKind]
        if isinstance(value, str) and value in allowed:
            return AgentKind(value)
        raise SEAgentDefinitionInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("description", mode="before")
    def validate_description(cls, value: JsonValue) -> str:
        """Check that ``description`` is short enough and says when to use the agent, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped description.

        Raises:
            SEAgentDefinitionInvalidDescription: If the value is no string, is empty, is longer than
                ``DESCRIPTION_MAX`` or has no sentence after the first one that starts with ``USE_WHEN``.
        """
        text = value.strip() if isinstance(value, str) else ""
        later_sentences = re.split(r"(?<=[.!?])\s+", text)[1:]
        if len(text) > cls.DESCRIPTION_MAX or not any(
            sentence.startswith(cls.USE_WHEN) for sentence in later_sentences
        ):
            raise SEAgentDefinitionInvalidDescription(
                f"Invalid description: {value!r}.",
                f"Must be at most {cls.DESCRIPTION_MAX} characters, with a later sentence starting {cls.USE_WHEN!r}.",
            )
        return text

    @field_validator("tier", mode="before")
    def validate_tier(cls, value: JsonValue) -> AgentTier:
        """Check that ``tier`` is an AgentTier or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            AgentTier: The member.

        Raises:
            SEAgentDefinitionInvalidTier: If the value is no AgentTier.
        """
        allowed = [member.value for member in AgentTier]
        if isinstance(value, str) and value in allowed:
            return AgentTier(value)
        raise SEAgentDefinitionInvalidTier(f"Invalid tier: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("tools", mode="before")
    def validate_tools(cls, value: JsonValue) -> List[AgentTool]:
        """Check that ``tools`` is a list of distinct AgentTool values, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[AgentTool]: The members.

        Raises:
            SEAgentDefinitionInvalidTools: If the value is no list, holds an unknown tool or holds a tool twice.
        """
        if value is None:
            return []
        allowed = [member.value for member in AgentTool]
        items = value if isinstance(value, list) else []
        names = [item for item in items if isinstance(item, str) and item in allowed]
        if not isinstance(value, list) or len(names) != len(value) or len(set(names)) != len(names):
            raise SEAgentDefinitionInvalidTools(
                f"Invalid tools: {value!r}.", f"Must list each tool once, out of {', '.join(allowed)}."
            )
        return [AgentTool(name) for name in names]

    @field_validator("handoff", mode="before")
    def validate_handoff(cls, value: JsonValue) -> str:
        """Check that ``handoff`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEAgentDefinitionInvalidHandoff: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentDefinitionInvalidHandoff(f"Invalid handoff: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("instructions", mode="before")
    def validate_instructions(cls, value: JsonValue) -> str:
        """Check that ``instructions`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEAgentDefinitionInvalidInstructions: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEAgentDefinitionInvalidInstructions(
                f"Invalid instructions: {value!r}.", "Must be a non-empty string."
            )
        return text

    @model_validator(mode="after")
    def validate_reading_kinds(self) -> AgentDefinition:  # noqa: N804
        """Check that a kind of ``READ_ONLY_KINDS`` has no tool outside ``READING_TOOLS``.

        Returns:
            AgentDefinition: This definition.

        Raises:
            SEAgentDefinitionWritingTools: If a reading kind of agent is given a writing tool.
        """
        if self.kind in self.READ_ONLY_KINDS and not self.is_read_only:
            allowed = ", ".join(sorted(tool.value for tool in self.READING_TOOLS))
            raise SEAgentDefinitionWritingTools(
                f"Writing tools given to the {self.kind.value} agent.", f"Must only list tools out of {allowed}."
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def is_read_only(self) -> bool:
        """Return whether the agent changes nothing.

        Returns:
            bool: ``True`` when every tool is in ``READING_TOOLS``.
        """
        return all(tool in self.READING_TOOLS for tool in self.tools)
