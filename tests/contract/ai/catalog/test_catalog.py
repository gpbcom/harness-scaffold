from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier


class TestCatalog:
    TIER_MODELS = {
        "claude-code": {AgentTier.STRONG: "opus", AgentTier.MID: "sonnet", AgentTier.LIGHT: "haiku"},
        "codex": {AgentTier.STRONG: "gpt-5-codex", AgentTier.MID: "gpt-5", AgentTier.LIGHT: "gpt-5-codex-mini"},
        "gemini": {
            AgentTier.STRONG: "gemini-2.5-pro",
            AgentTier.MID: "gemini-2.5-flash",
            AgentTier.LIGHT: "gemini-2.5-flash-lite",
        },
        "cursor": {AgentTier.STRONG: "default", AgentTier.MID: "default", AgentTier.LIGHT: "default"},
    }

    def test_every_adapter_has_the_catalogue_of_its_provider(
        self, adapter: AiToolAdapter, adapter_case: Dict[str, str]
    ) -> None:
        catalog = adapter.catalog()

        assert catalog is not None
        assert catalog.provider == adapter_case["provider"]

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_a_tier_gives_the_model_of_today(
        self, adapter: AiToolAdapter, adapter_case: Dict[str, str], tier: AgentTier
    ) -> None:
        assert adapter.model_for_tier(tier) == self.TIER_MODELS[adapter_case["id"]][tier]

    def test_the_models_match_the_expected_list_of_the_case(
        self, adapter: AiToolAdapter, adapter_case: Dict[str, str]
    ) -> None:
        models = [adapter.model_for_tier(tier) for tier in (AgentTier.STRONG, AgentTier.MID, AgentTier.LIGHT)]

        assert models == adapter_case["models"].split(",")

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_every_tiers_model_has_an_entry_whose_unknown_figures_are_not_known(
        self, adapter: AiToolAdapter, tier: AgentTier
    ) -> None:
        catalog = adapter.catalog()
        assert catalog is not None

        entries = [entry for entry in catalog.models if entry.name == adapter.model_for_tier(tier)]

        assert len(entries) == 1
        for field in ("turn_limit", "context_tokens", "input_usd_per_token", "output_usd_per_token"):
            assert field in type(entries[0]).model_fields
            assert getattr(entries[0], field) is None
