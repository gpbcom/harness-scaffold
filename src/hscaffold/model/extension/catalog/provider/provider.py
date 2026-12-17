from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.catalog.entry.entry import ModelEntry
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel
from hscaffold.model.extension.catalog.provider.exception import (
    SEProviderCatalogInvalidModels,
    SEProviderCatalogInvalidProvider,
    SEProviderCatalogInvalidReasoning,
    SEProviderCatalogInvalidReasoningKind,
    SEProviderCatalogInvalidTiers,
    SEProviderCatalogInvalidVersion,
    SEProviderCatalogReasoningMismatch,
    SEProviderCatalogTierWithoutModel,
)


class ProviderCatalog(BaseModel):
    """The model catalogue of one provider: its tiers, reasoning settings and models.

    Attributes:
        PROVIDER_PATTERN (str): The pattern of a provider id.
        provider (str): The id of the provider.
        version (str): The version of the catalogue.
        reasoning_kind (Optional[ReasoningKind]): The kind of reasoning setting, or ``None`` without one.
        tiers (Dict[AgentTier, str]): The name of the model of each tier.
        reasoning (Dict[ReasoningLevel, str]): The provider's own setting of each reasoning level.
        models (List[ModelEntry]): The models of the provider.
    """

    PROVIDER_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        validate_default=True,
    )

    provider: str = Field(default=None, description="The id of the provider.")  # type: ignore[assignment,arg-type]
    version: str = Field(default=None, description="The version of the catalogue.")  # type: ignore[assignment,arg-type]
    reasoning_kind: Optional[ReasoningKind] = Field(default=None, description="The kind of reasoning setting.")
    tiers: Dict[AgentTier, str] = Field(default=None, description="The name of the model of each tier.")  # type: ignore[assignment,arg-type]
    reasoning: Dict[ReasoningLevel, str] = Field(
        default_factory=dict, description="The provider's own setting of each reasoning level."
    )
    models: List[ModelEntry] = Field(default=None, description="The models of the provider.")  # type: ignore[assignment,arg-type]

    @field_validator("provider", mode="before")
    def validate_provider(cls, value: JsonValue) -> str:
        """Check that the provider id is a kebab-case string.

        Args:
            value (JsonValue): The raw provider id.

        Returns:
            str: The stripped provider id.

        Raises:
            SEProviderCatalogInvalidProvider: If the value is not a kebab-case id.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.PROVIDER_PATTERN, value.strip()):
            raise SEProviderCatalogInvalidProvider(
                f"Invalid provider: {value!r}.",
                "Must be lower-case words of letters and digits joined by hyphens.",
            )
        return value.strip()

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> str:
        """Check that the version is a non-empty string.

        Args:
            value (JsonValue): The raw version.

        Returns:
            str: The stripped version.

        Raises:
            SEProviderCatalogInvalidVersion: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEProviderCatalogInvalidVersion(
                f"Invalid version: {value!r}.",
                "Must be a non-empty string, never a number.",
            )
        return value.strip()

    @field_validator("reasoning_kind", mode="before")
    def validate_reasoning_kind(cls, value: JsonValue) -> Optional[ReasoningKind]:
        """Check that the reasoning kind is a reasoning kind, its value or ``None``.

        Args:
            value (JsonValue): The raw reasoning kind.

        Returns:
            Optional[ReasoningKind]: The reasoning kind, or ``None``.

        Raises:
            SEProviderCatalogInvalidReasoningKind: If the value is not a reasoning kind.
        """
        if value is None:
            return None
        try:
            if isinstance(value, str):
                return ReasoningKind(value)
        except ValueError as error:
            raise SEProviderCatalogInvalidReasoningKind(
                f"Invalid reasoning_kind: {value!r}.",
                "Must be effort, reasoning-effort or thinking-budget.",
            ) from error
        raise SEProviderCatalogInvalidReasoningKind(
            f"Invalid reasoning_kind: {value!r}.",
            "Must be effort, reasoning-effort or thinking-budget.",
        )

    @field_validator("tiers", mode="before")
    def validate_tiers(cls, value: JsonValue) -> Dict[AgentTier, str]:
        """Check that every tier names a model, and no other key is present.

        Args:
            value (JsonValue): The raw tiers.

        Returns:
            Dict[AgentTier, str]: The model name of each tier.

        Raises:
            SEProviderCatalogInvalidTiers: If the value is not a mapping of exactly the three tiers.
        """
        tiers: Dict[AgentTier, str] = {}
        if isinstance(value, dict):
            for key, name in value.items():
                try:
                    tier = AgentTier(key)
                except ValueError as error:
                    raise SEProviderCatalogInvalidTiers(
                        f"Invalid tiers: {value!r}.",
                        "Must hold only the strong, mid and light tiers.",
                    ) from error
                if not isinstance(name, str) or not name.strip():
                    raise SEProviderCatalogInvalidTiers(
                        f"Invalid tiers: {value!r}.",
                        "Must name each model with a non-empty string.",
                    )
                tiers[tier] = name.strip()
        if len(tiers) != len(AgentTier):
            raise SEProviderCatalogInvalidTiers(
                f"Invalid tiers: {value!r}.",
                "Must be a mapping of exactly the strong, mid and light tiers.",
            )
        return tiers

    @field_validator("reasoning", mode="before")
    def validate_reasoning(cls, value: JsonValue) -> Dict[ReasoningLevel, str]:
        """Check that every reasoning level holds a non-empty string or a whole number.

        Args:
            value (JsonValue): The raw reasoning settings.

        Returns:
            Dict[ReasoningLevel, str]: The setting of each level, an empty mapping for ``None``.

        Raises:
            SEProviderCatalogInvalidReasoning: If the value is not a mapping of levels to settings.
        """
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise SEProviderCatalogInvalidReasoning(
                f"Invalid reasoning: {value!r}.",
                "Must be a mapping of reasoning levels to settings.",
            )
        reasoning: Dict[ReasoningLevel, str] = {}
        for key, setting in value.items():
            try:
                level = ReasoningLevel(key)
            except ValueError as error:
                raise SEProviderCatalogInvalidReasoning(
                    f"Invalid reasoning: {value!r}.",
                    "Must hold only the low, medium and high levels.",
                ) from error
            if isinstance(setting, bool) or not isinstance(setting, (str, int)) or not str(setting).strip():
                raise SEProviderCatalogInvalidReasoning(
                    f"Invalid reasoning: {value!r}.",
                    "Must give each level a non-empty string or a whole number.",
                )
            reasoning[level] = str(setting).strip()
        return reasoning

    @field_validator("models", mode="before")
    def validate_models(cls, value: JsonValue) -> List[ModelEntry]:
        """Check that the models are entries with unique names.

        Args:
            value (JsonValue): The raw models.

        Returns:
            List[ModelEntry]: The model entries.

        Raises:
            SEProviderCatalogInvalidModels: If the value is not a list of entries with unique names.
        """
        if not isinstance(value, list):
            raise SEProviderCatalogInvalidModels(
                f"Invalid models: {value!r}.",
                "Must be a list of model entries.",
            )
        entries: List[ModelEntry] = []
        for item in value:
            if isinstance(item, ModelEntry):
                entries.append(item)
            elif isinstance(item, dict):
                entries.append(ModelEntry.model_validate(item))
            else:
                raise SEProviderCatalogInvalidModels(
                    f"Invalid models: {value!r}.",
                    "Must be a list of model entries or mappings of one.",
                )
        names = [entry.name for entry in entries]
        if len(set(names)) != len(names):
            raise SEProviderCatalogInvalidModels(
                f"Invalid models: {value!r}.",
                "Must name each model once.",
            )
        return entries

    @model_validator(mode="after")
    def validate_catalog(self) -> ProviderCatalog:  # noqa: N804
        """Check the reasoning against its kind, and every tier against the models.

        Returns:
            ProviderCatalog: This catalogue.

        Raises:
            SEProviderCatalogReasoningMismatch: If the reasoning and its kind do not go together.
            SEProviderCatalogTierWithoutModel: If a tier names a model with no entry.
        """
        if self.reasoning_kind is None and self.reasoning:
            raise SEProviderCatalogReasoningMismatch(
                f"Invalid reasoning: {self.reasoning!r}.",
                "Must be empty when there is no reasoning_kind.",
            )
        if self.reasoning_kind is not None and set(self.reasoning) != set(ReasoningLevel):
            raise SEProviderCatalogReasoningMismatch(
                f"Invalid reasoning: {self.reasoning!r}.",
                "Must hold the low, medium and high levels when there is a reasoning_kind.",
            )
        known = {entry.name for entry in self.models}
        for tier, name in self.tiers.items():
            if name not in known:
                raise SEProviderCatalogTierWithoutModel(
                    f"Invalid tier {tier.value}: {name!r}.",
                    "Must name a model that has an entry in models.",
                )
        return self
