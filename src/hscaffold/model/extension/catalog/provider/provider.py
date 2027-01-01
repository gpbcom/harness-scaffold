from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    field_serializer,
    field_validator,
    model_validator,
)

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
from hscaffold.model.extension.catalog.provider.reasoning.exception import SEInvalidProviderReasoningException
from hscaffold.model.extension.catalog.provider.reasoning.reasoning import ProviderReasoning
from hscaffold.model.extension.catalog.provider.tier.exception import SEInvalidProviderTiersException
from hscaffold.model.extension.catalog.provider.tier.tier import ProviderTiers


class ProviderCatalog(BaseModel):
    """The model catalogue of one provider: its tiers, reasoning settings and models.

    Attributes:
        PROVIDER_PATTERN (str): The pattern of a provider id.
        provider (str): The id of the provider.
        version (str): The version of the catalogue.
        reasoning_kind (Optional[ReasoningKind]): The kind of reasoning setting, or ``None`` without one.
        tiers (ProviderTiers): The name of the model of each tier.
        reasoning (Optional[ProviderReasoning]): The provider's own setting of each reasoning level, or ``None``
            without one.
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
    tiers: ProviderTiers = Field(default=None, description="The name of the model of each tier.")  # type: ignore[assignment,arg-type]
    reasoning: Optional[ProviderReasoning] = Field(
        default=None, description="The provider's own setting of each reasoning level."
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
    def validate_tiers(cls, value: Union[JsonValue, ProviderTiers]) -> ProviderTiers:
        """Check that every tier names a model, and no other key is present.

        Args:
            value (Union[JsonValue, ProviderTiers]): The raw tiers.

        Returns:
            ProviderTiers: The model name of each tier.

        Raises:
            SEProviderCatalogInvalidTiers: If the value is not a mapping of exactly the three tiers.
        """
        try:
            return ProviderTiers.model_validate(value)
        except (SEInvalidProviderTiersException, ValidationError) as error:
            raise SEProviderCatalogInvalidTiers(
                f"Invalid tiers: {value!r}.",  # noqa: E501
                "Must map exactly the strong, mid and light tiers to non-empty model names.",
            ) from error

    @field_validator("reasoning", mode="before")
    def validate_reasoning(cls, value: Union[JsonValue, ProviderReasoning]) -> Optional[ProviderReasoning]:
        """Check that the reasoning holds the setting of each reasoning level, or nothing.

        Args:
            value (Union[JsonValue, ProviderReasoning]): The raw reasoning settings.

        Returns:
            Optional[ProviderReasoning]: The settings, ``None`` for ``None`` or an empty mapping.

        Raises:
            SEProviderCatalogInvalidReasoning: If the value is not a mapping of levels to settings.
            SEProviderCatalogReasoningMismatch: If a mapping of valid settings lacks a level.

        Notes:
            The levels a mapping lacks are filled in before it is read, so that an invalid level or setting is told
            apart from a missing level.
        """
        if value is None or value == {}:
            return None
        if isinstance(value, ProviderReasoning):
            return value
        refusal = SEProviderCatalogInvalidReasoning(
            f"Invalid reasoning: {value!r}.",  # noqa: E501
            "Must map the low, medium and high levels to non-empty strings or whole numbers.",
        )
        if not isinstance(value, dict):
            raise refusal
        filled: Dict[str, JsonValue] = {level.value: level.value for level in ReasoningLevel}
        filled.update(value)
        try:
            reasoning = ProviderReasoning.model_validate(filled)
        except (SEInvalidProviderReasoningException, ValidationError) as error:
            raise refusal from error
        if len(value) != len(ReasoningLevel):
            raise SEProviderCatalogReasoningMismatch(
                f"Invalid reasoning: {value!r}.",  # noqa: E501
                "Must hold the low, medium and high levels.",
            )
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
        if self.reasoning_kind is None and self.reasoning is not None:
            raise SEProviderCatalogReasoningMismatch(
                f"Invalid reasoning: {self.reasoning!r}.",
                "Must be empty when there is no reasoning_kind.",
            )
        if self.reasoning_kind is not None and self.reasoning is None:
            raise SEProviderCatalogReasoningMismatch(
                f"Invalid reasoning: {self.reasoning!r}.",
                "Must hold the low, medium and high levels when there is a reasoning_kind.",
            )
        known = {entry.name for entry in self.models}
        for tier in AgentTier:
            name = self.tiers.model_for(tier)
            if name not in known:
                raise SEProviderCatalogTierWithoutModel(
                    f"Invalid tier {tier.value}: {name!r}.",
                    "Must name a model that has an entry in models.",
                )
        return self

    @field_serializer("tiers")
    def serialize_tiers(self, tiers: ProviderTiers) -> Dict[str, str]:
        """Write the tiers back as the mapping of tier to model name.

        Args:
            tiers (ProviderTiers): The tiers of the catalogue.

        Returns:
            Dict[str, str]: The model name of each tier.
        """
        return tiers.model_dump()

    @field_serializer("reasoning")
    def serialize_reasoning(self, reasoning: Optional[ProviderReasoning]) -> Dict[str, str]:
        """Write the reasoning back as the mapping of level to setting.

        Args:
            reasoning (Optional[ProviderReasoning]): The reasoning settings of the catalogue.

        Returns:
            Dict[str, str]: The setting of each level, empty without reasoning.
        """
        return {} if reasoning is None else reasoning.model_dump()
