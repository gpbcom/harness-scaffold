from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.extension.registry.source.content.exception import (
    SEPackContentInvalidHooks,
    SEPackContentInvalidPin,
    SEPackContentInvalidServers,
    SEPackContentInvalidSkills,
    SEPackContentMixedKinds,
)
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.hook.entry.entry import PackHookEntry
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.server.entry.entry import PackServerEntry


class PackContent(BaseModel):
    """What one installed pack of skills, hooks or MCP servers holds (E-F3-04).

    Attributes:
        FIELDS (ClassVar[Dict[PackKind, str]]): The field that holds the items of each kind of pack held.
        pin (PackPin): The pin of the pack.
        skills (List[SkillDefinition]): The skills of a skill pack.
        hooks (List[PackHookEntry]): The hooks of a hook pack.
        servers (List[PackServerEntry]): The servers of an MCP server pack.
    """

    FIELDS: ClassVar[Dict[PackKind, str]] = {
        PackKind.SKILL: "skills",
        PackKind.HOOK: "hooks",
        PackKind.MCP_SERVER: "servers",
    }

    model_config = ConfigDict(extra="forbid", frozen=True)

    pin: PackPin = Field(description="The pin of the pack.")
    skills: List[SkillDefinition] = Field(default_factory=list, description="The skills of a skill pack.")
    hooks: List[PackHookEntry] = Field(default_factory=list, description="The hooks of a hook pack.")
    servers: List[PackServerEntry] = Field(default_factory=list, description="The servers of an MCP server pack.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("pin", mode="before")
    def validate_pin(cls, value: Union[JsonValue, PackPin]) -> PackPin:
        """Check that ``pin`` pins a pack of skills, hooks or MCP servers.

        Args:
            value (Union[JsonValue, PackPin]): The raw input.

        Returns:
            PackPin: The pin.

        Raises:
            SEPackContentInvalidPin: If the value is no pin, or pins another kind of pack.
        """
        allowed: str = ", ".join(kind.value for kind in cls.FIELDS)
        if isinstance(value, (dict, PackPin)):
            pin = PackPin.model_validate(value)
            if pin.kind in cls.FIELDS:
                return pin
        raise SEPackContentInvalidPin(
            f"Invalid pin: {type(value).__name__}.", f"Must be the pin of a pack of kind {allowed}."
        )

    @field_validator("skills", mode="before")
    def validate_skills(cls, value: Union[JsonValue, List[SkillDefinition]]) -> List[Union[JsonValue, SkillDefinition]]:
        """Check that ``skills`` is a list of skills.

        Args:
            value (Union[JsonValue, List[SkillDefinition]]): The raw input.

        Returns:
            List[Union[JsonValue, SkillDefinition]]: The items, each validated next as a ``SkillDefinition``.

        Raises:
            SEPackContentInvalidSkills: If the value is no list of skills.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(isinstance(item, (dict, SkillDefinition)) for item in value):
            return list(value)
        raise SEPackContentInvalidSkills(f"Invalid skills: {type(value).__name__}.", "Must be a list of skills.")

    @field_validator("hooks", mode="before")
    def validate_hooks(cls, value: Union[JsonValue, List[PackHookEntry]]) -> List[Union[JsonValue, PackHookEntry]]:
        """Check that ``hooks`` is a list of hooks.

        Args:
            value (Union[JsonValue, List[PackHookEntry]]): The raw input.

        Returns:
            List[Union[JsonValue, PackHookEntry]]: The items, each validated next as a ``PackHookEntry``.

        Raises:
            SEPackContentInvalidHooks: If the value is no list of hooks.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(isinstance(item, (dict, PackHookEntry)) for item in value):
            return list(value)
        raise SEPackContentInvalidHooks(f"Invalid hooks: {type(value).__name__}.", "Must be a list of hooks.")

    @field_validator("servers", mode="before")
    def validate_servers(
        cls, value: Union[JsonValue, List[PackServerEntry]]
    ) -> List[Union[JsonValue, PackServerEntry]]:
        """Check that ``servers`` is a list of servers.

        Args:
            value (Union[JsonValue, List[PackServerEntry]]): The raw input.

        Returns:
            List[Union[JsonValue, PackServerEntry]]: The items, each validated next as a ``PackServerEntry``.

        Raises:
            SEPackContentInvalidServers: If the value is no list of servers.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(isinstance(item, (dict, PackServerEntry)) for item in value):
            return list(value)
        raise SEPackContentInvalidServers(f"Invalid servers: {type(value).__name__}.", "Must be a list of servers.")

    @model_validator(mode="after")
    def validate_kinds(self) -> PackContent:  # noqa: N804
        """Check that only the list of the pin's kind holds items, and that it holds at least one.

        Returns:
            PackContent: The content.

        Raises:
            SEPackContentMixedKinds: If another list holds items, or the list of the pin's kind holds none.
        """
        held: List[str] = [name for name in self.FIELDS.values() if getattr(self, name)]
        expected: str = self.FIELDS[self.pin.kind]
        if held != [expected]:
            raise SEPackContentMixedKinds(
                f"Invalid content of a {self.pin.kind.value} pack: items in {held}.",
                f"Must hold at least one item in {expected} and none elsewhere.",
            )
        return self
