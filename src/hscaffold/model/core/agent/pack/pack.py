from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.pack.exception import (
    SEAgentPackDuplicateKind,
    SEAgentPackInvalidAgents,
    SEAgentPackInvalidName,
)
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class AgentPack(BaseModel):
    """A named set of agent definitions, one per kind, which every AI tool adapter renders (REQ-T05-15).

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        DEFAULT_NAME (ClassVar[str]): The name of the pack the engine ships.
        NAME_PATTERN (ClassVar[str]): The pattern of a pack's name, in kebab-case (D38).
        name (str): The name of the pack.
        agents (List[AgentDefinition]): The definitions, in order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    DEFAULT_NAME: ClassVar[str] = "default"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    name: str = Field(description="The name of the pack.")
    agents: List[AgentDefinition] = Field(description="The definitions, in order.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is in kebab-case.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The name.

        Raises:
            SEAgentPackInvalidName: If the value is no string in kebab-case.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.NAME_PATTERN, value):
            raise SEAgentPackInvalidName(f"Invalid name: {value!r}.", "Must be in kebab-case.")
        return value

    @field_validator("agents", mode="before")
    def validate_agents(cls, value: Union[JsonValue, List[AgentDefinition]]) -> Union[JsonValue, List[AgentDefinition]]:
        """Check that ``agents`` is a list of definitions or mappings.

        Args:
            value (Union[JsonValue, List[AgentDefinition]]): The raw input.

        Returns:
            Union[JsonValue, List[AgentDefinition]]: The list, whose mappings are then read as definitions.

        Raises:
            SEAgentPackInvalidAgents: If the value is no list or an item is no definition or mapping.
        """
        if not isinstance(value, list) or not all(isinstance(item, (AgentDefinition, dict)) for item in value):
            raise SEAgentPackInvalidAgents(f"Invalid agents: {value!r}.", "Must be a list of agent definitions.")
        return value

    @model_validator(mode="after")
    def validate_unique_kinds(self) -> AgentPack:  # noqa: N804
        """Check that each kind of agent is defined once.

        Returns:
            AgentPack: This pack.

        Raises:
            SEAgentPackDuplicateKind: If two definitions are of one kind.
        """
        kinds = self.kinds
        duplicates = sorted({kind.value for kind in kinds if kinds.count(kind) > 1})
        if duplicates:
            raise SEAgentPackDuplicateKind(
                f"The pack {self.name!r} defines twice: {', '.join(duplicates)}.", "Define each kind of agent once."
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def kinds(self) -> List[AgentKind]:
        """Return the kinds of agent of the pack.

        Returns:
            List[AgentKind]: The kinds, in the order of the definitions.
        """
        return [definition.kind for definition in self.agents]

    def agent(self, kind: AgentKind) -> Optional[AgentDefinition]:
        """Return the definition of one kind of agent.

        Args:
            kind (AgentKind): The kind of agent.

        Returns:
            Optional[AgentDefinition]: The definition, or ``None`` when the pack has none of this kind.
        """
        return next((definition for definition in self.agents if definition.kind == kind), None)

    def replaced_by(self, other: AgentPack) -> AgentPack:
        """Return this pack with the definitions another pack holds for its kinds.

        Args:
            other (AgentPack): The pack whose definitions win.

        Returns:
            AgentPack: A pack with this name and order. A kind only ``other`` holds is left out.
        """
        replacements = [other.agent(definition.kind) or definition for definition in self.agents]
        return AgentPack(name=self.name, agents=replacements)
