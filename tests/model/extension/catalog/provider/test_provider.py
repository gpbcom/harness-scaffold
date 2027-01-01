from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.catalog.entry.entry import ModelEntry
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel
from hscaffold.model.extension.catalog.provider.exception import (
    SEInvalidProviderCatalogException,
    SEProviderCatalogInvalidModels,
    SEProviderCatalogInvalidProvider,
    SEProviderCatalogInvalidReasoning,
    SEProviderCatalogInvalidReasoningKind,
    SEProviderCatalogInvalidTiers,
    SEProviderCatalogInvalidVersion,
    SEProviderCatalogReasoningMismatch,
    SEProviderCatalogTierWithoutModel,
)
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog
from hscaffold.model.extension.catalog.provider.reasoning.reasoning import ProviderReasoning
from hscaffold.model.extension.catalog.provider.tier.tier import ProviderTiers

TIERS: Dict[str, JsonValue] = {"strong": "opus", "mid": "sonnet", "light": "haiku"}
MODELS: JsonValue = [{"name": "opus"}, {"name": "sonnet"}, {"name": "haiku"}]
LEVELS: Dict[str, JsonValue] = {"low": "low", "medium": "medium", "high": "high"}


def a_catalog(**changes: JsonValue) -> ProviderCatalog:
    data: Dict[str, JsonValue] = {"provider": "claude-code", "version": "1", "tiers": TIERS, "models": MODELS}
    data.update(changes)
    return ProviderCatalog.model_validate(data)


class TestProviderCatalog:
    def test_defaults(self) -> None:
        catalog = a_catalog()
        assert catalog.reasoning_kind is None
        assert catalog.reasoning is None
        assert catalog.provider == "claude-code"
        assert catalog.version == "1"

    def test_full_valid_construction(self) -> None:
        catalog = ProviderCatalog.model_validate(
            {
                "provider": "claude-code",
                "version": " 2 ",
                "reasoning-kind": ReasoningKind.EFFORT,
                "tiers": {AgentTier.STRONG: " opus ", AgentTier.MID: "sonnet", AgentTier.LIGHT: "haiku"},
                "reasoning": {ReasoningLevel.LOW: "low", "medium": "medium", "high": "high"},
                "models": [ModelEntry(name="opus"), {"name": "sonnet", "turn-limit": 20}, {"name": "haiku"}],
            }
        )
        assert catalog.version == "2"
        assert catalog.reasoning_kind is ReasoningKind.EFFORT
        assert catalog.tiers == ProviderTiers(strong="opus", mid="sonnet", light="haiku")
        assert catalog.reasoning == ProviderReasoning(low="low", medium="medium", high="high")
        assert [entry.name for entry in catalog.models] == ["opus", "sonnet", "haiku"]
        assert catalog.models[1].turn_limit == 20

    def test_none_becomes_the_default(self) -> None:
        catalog = a_catalog(reasoning=None, reasoning_kind=None)
        assert catalog.reasoning is None
        assert catalog.reasoning_kind is None

    def test_kebab_case_keys_and_field_names_are_both_accepted(self) -> None:
        kebab: Dict[str, JsonValue] = {"reasoning-kind": "effort", "reasoning": LEVELS}
        by_key = a_catalog(**kebab)
        by_name = a_catalog(reasoning_kind="effort", reasoning=LEVELS)
        assert by_key == by_name

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("provider", "", SEProviderCatalogInvalidProvider),
            ("provider", "Claude Code", SEProviderCatalogInvalidProvider),
            ("provider", "claude_code", SEProviderCatalogInvalidProvider),
            ("provider", "claude--code", SEProviderCatalogInvalidProvider),
            ("provider", "-claude", SEProviderCatalogInvalidProvider),
            ("provider", "claude-", SEProviderCatalogInvalidProvider),
            ("provider", 5, SEProviderCatalogInvalidProvider),
            ("provider", None, SEProviderCatalogInvalidProvider),
            ("version", "", SEProviderCatalogInvalidVersion),
            ("version", "  ", SEProviderCatalogInvalidVersion),
            ("version", 1, SEProviderCatalogInvalidVersion),
            ("version", 1.5, SEProviderCatalogInvalidVersion),
            ("version", True, SEProviderCatalogInvalidVersion),
            ("version", None, SEProviderCatalogInvalidVersion),
            ("reasoning_kind", "budget", SEProviderCatalogInvalidReasoningKind),
            ("reasoning_kind", 3, SEProviderCatalogInvalidReasoningKind),
            ("tiers", None, SEProviderCatalogInvalidTiers),
            ("tiers", {"strong": "opus", "mid": "sonnet"}, SEProviderCatalogInvalidTiers),
            ("tiers", {**TIERS, "extreme": "opus"}, SEProviderCatalogInvalidTiers),
            ("tiers", {"strong": "opus", "mid": "sonnet", "light": ""}, SEProviderCatalogInvalidTiers),
            ("tiers", {"strong": "opus", "mid": "sonnet", "light": 3}, SEProviderCatalogInvalidTiers),
            ("tiers", ["opus", "sonnet", "haiku"], SEProviderCatalogInvalidTiers),
            ("tiers", "opus", SEProviderCatalogInvalidTiers),
            ("tiers", {}, SEProviderCatalogInvalidTiers),
            ("reasoning", ["low"], SEProviderCatalogInvalidReasoning),
            ("reasoning", "low", SEProviderCatalogInvalidReasoning),
            ("reasoning", {**LEVELS, "extreme": "x"}, SEProviderCatalogInvalidReasoning),
            ("reasoning", {**LEVELS, "low": " "}, SEProviderCatalogInvalidReasoning),
            ("reasoning", {"extreme": "x"}, SEProviderCatalogInvalidReasoning),
            ("reasoning", {"low": ""}, SEProviderCatalogInvalidReasoning),
            ("reasoning", {"low": True}, SEProviderCatalogInvalidReasoning),
            ("reasoning", {"low": 1.5}, SEProviderCatalogInvalidReasoning),
            ("models", None, SEProviderCatalogInvalidModels),
            ("models", "opus", SEProviderCatalogInvalidModels),
            ("models", [{"name": "opus"}, {"name": "opus"}], SEProviderCatalogInvalidModels),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_catalog(**{field: bad})

    @pytest.mark.parametrize("field", ["provider", "version", "tiers", "models"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"provider": "claude-code", "version": "1", "tiers": TIERS, "models": MODELS}
        del data[field]
        with pytest.raises(SEInvalidModelException):
            ProviderCatalog.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValueError, match="extra"):
            a_catalog(speed="fast")

    def test_the_model_is_frozen(self) -> None:
        catalog = a_catalog()
        with pytest.raises(ValidationError):
            catalog.provider = "other"

    def test_round_trip(self) -> None:
        catalog = a_catalog(reasoning_kind="thinking-budget", reasoning={"low": 1024, "medium": 4096, "high": 16384})
        assert ProviderCatalog.model_validate(catalog.model_dump()) == catalog
        assert ProviderCatalog.model_validate(catalog.model_dump(by_alias=True)) == catalog

    def test_an_int_reasoning_value_becomes_its_decimal_string(self) -> None:
        catalog = a_catalog(reasoning_kind="thinking-budget", reasoning={"low": 1024, "medium": 4096, "high": 16384})
        assert catalog.reasoning is not None
        assert catalog.reasoning.setting_for(ReasoningLevel.LOW) == "1024"
        assert catalog.reasoning.setting_for(ReasoningLevel.HIGH) == "16384"

    def test_a_numeric_version_is_refused(self) -> None:
        with pytest.raises(SEProviderCatalogInvalidVersion):
            a_catalog(version=2)

    def test_a_reasoning_without_a_reasoning_kind_is_refused(self) -> None:
        with pytest.raises(SEProviderCatalogReasoningMismatch):
            a_catalog(reasoning=LEVELS)

    @pytest.mark.parametrize(
        "reasoning",
        [{}, {"low": "low"}, {"low": "low", "high": "high"}],
    )
    def test_a_reasoning_kind_with_fewer_than_three_levels_is_refused(self, reasoning: JsonValue) -> None:
        with pytest.raises(SEProviderCatalogReasoningMismatch):
            a_catalog(reasoning_kind="effort", reasoning=reasoning)

    def test_a_tier_whose_model_has_no_entry_is_refused(self) -> None:
        with pytest.raises(SEProviderCatalogTierWithoutModel):
            a_catalog(models=[{"name": "opus"}, {"name": "sonnet"}])

    def test_an_empty_reasoning_mapping_becomes_none(self) -> None:
        assert a_catalog(reasoning={}).reasoning is None

    def test_tiers_and_reasoning_models_are_accepted(self) -> None:
        tiers = ProviderTiers(strong="opus", mid="sonnet", light="haiku")
        reasoning = ProviderReasoning(low="low", medium="medium", high="high")
        catalog = ProviderCatalog.model_validate(
            {
                "provider": "claude-code",
                "version": "1",
                "reasoning-kind": "effort",
                "tiers": tiers,
                "reasoning": reasoning,
                "models": MODELS,
            }
        )
        assert catalog.tiers == tiers
        assert catalog.reasoning == reasoning

    def test_a_catalogue_file_is_read_into_the_models_and_written_back_unchanged(self) -> None:
        data = yaml.safe_load(
            """
            provider: google
            version: "1"
            reasoning-kind: thinking-budget
            tiers:
              strong: pro
              mid: flash
              light: lite
            reasoning:
              low: "1024"
              medium: "8192"
              high: "24576"
            models:
            - name: pro
            - name: flash
            - name: lite
            """
        )
        catalog = ProviderCatalog.model_validate(data)

        assert catalog.tiers == ProviderTiers(strong="pro", mid="flash", light="lite")
        assert catalog.reasoning == ProviderReasoning(low="1024", medium="8192", high="24576")
        for dumped in (catalog.model_dump(), catalog.model_dump(mode="json", by_alias=True)):
            for field in ("tiers", "reasoning"):
                assert list(dumped[field].items()) == list(data[field].items())

    def test_no_reasoning_is_written_as_an_empty_mapping(self) -> None:
        catalog = a_catalog()
        assert catalog.model_dump()["reasoning"] == {}
        assert catalog.model_dump(mode="json", by_alias=True)["reasoning"] == {}

    def test_every_exception_is_a_provider_catalog_exception(self) -> None:
        for exception in (
            SEProviderCatalogInvalidModels,
            SEProviderCatalogInvalidProvider,
            SEProviderCatalogInvalidReasoning,
            SEProviderCatalogInvalidReasoningKind,
            SEProviderCatalogInvalidTiers,
            SEProviderCatalogInvalidVersion,
            SEProviderCatalogReasoningMismatch,
            SEProviderCatalogTierWithoutModel,
        ):
            assert issubclass(exception, SEInvalidProviderCatalogException)
        assert issubclass(SEInvalidProviderCatalogException, SEInvalidModelException)
