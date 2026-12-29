from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.exception import (
    SEAgentKindCatalogInvalidKinds,
    SEAgentKindCatalogMissingKind,
    SEAgentKindCatalogUnknownKind,
)
from hscaffold.model.engine.orchestrator.run.agent.kind.entry.entry import AgentKindEntry
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class AgentKindCatalog(BaseModel):
    """The ``agent-kinds`` section: the entry of every agent kind.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads kebab-case keys.
        kinds (Dict[AgentKind, AgentKindEntry]): The entry of each kind.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    kinds: Dict[AgentKind, AgentKindEntry] = Field(description="The entry of each agent kind.")

    @field_validator("kinds", mode="before")
    def validate_kinds(cls, value: JsonValue) -> Dict[AgentKind, AgentKindEntry]:
        """Check the entries of the kinds.

        Args:
            value (JsonValue): The raw mapping, or a mapping of ``AgentKindEntry``.

        Returns:
            Dict[AgentKind, AgentKindEntry]: The entries by kind.

        Raises:
            SEAgentKindCatalogInvalidKinds: If the value is not a mapping.
            SEAgentKindCatalogUnknownKind: If a key is no agent kind.
        """
        if not isinstance(value, dict):
            raise SEAgentKindCatalogInvalidKinds(
                f"Invalid kinds: {value!r}.",  # noqa: E501
                "Must be a mapping from each agent kind to its entry.",
            )
        kinds: Dict[AgentKind, AgentKindEntry] = {}
        for key, entry in value.items():
            if not isinstance(key, str) or key not in [kind.value for kind in AgentKind]:
                raise SEAgentKindCatalogUnknownKind(
                    f"Invalid kinds key: {key!r}.",  # noqa: E501
                    f"Must be one of {', '.join(kind.value for kind in AgentKind)}.",
                )
            kinds[AgentKind(key)] = entry if isinstance(entry, AgentKindEntry) else AgentKindEntry.model_validate(entry)
        return kinds

    @model_validator(mode="after")
    def validate_every_kind(self) -> AgentKindCatalog:  # noqa: N804
        """Check that every agent kind has an entry.

        Returns:
            AgentKindCatalog: The catalogue itself.

        Raises:
            SEAgentKindCatalogMissingKind: If a kind has no entry.
        """
        missing: List[str] = [kind.value for kind in AgentKind if kind not in self.kinds]
        if missing:
            raise SEAgentKindCatalogMissingKind(
                f"Invalid kinds: no entry for {', '.join(missing)}.",  # noqa: E501
                "Must be one entry for each agent kind.",
            )
        return self
