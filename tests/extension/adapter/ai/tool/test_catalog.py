from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.catalog.exception import SECatalogMissing, SECatalogUnparsable
from hscaffold.model.extension.adapter.ai.exception import SEAdapterTierUnknown
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from tests.extension.adapter.ai.tool.catalog_ai_tool import CatalogAiTool


class TestCatalog:
    def test_the_packaged_anthropic_catalogue_is_read_once_per_instance(self) -> None:
        adapter = CatalogAiTool()

        first = adapter.catalog()

        assert first is not None
        assert first.provider == "anthropic"
        assert adapter.catalog() is first

    def test_each_instance_reads_its_own_catalogue(self) -> None:
        assert CatalogAiTool().catalog() == CatalogAiTool().catalog()

    def test_without_a_provider_there_is_no_catalogue_and_the_tier_models_are_used(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CATALOG_PROVIDER", None)
        monkeypatch.setattr(CatalogAiTool, "TIER_MODELS", {AgentTier.STRONG: "own-model"})
        adapter = CatalogAiTool()

        assert adapter.catalog() is None
        assert adapter.model_for_tier(AgentTier.STRONG) == "own-model"

    @pytest.mark.parametrize(
        ("tier", "model"),
        [(AgentTier.STRONG, "opus"), (AgentTier.MID, "sonnet"), (AgentTier.LIGHT, "haiku")],
    )
    def test_each_tier_gives_the_model_of_the_catalogue(self, tier: AgentTier, model: str) -> None:
        assert CatalogAiTool().model_for_tier(tier) == model

    def test_the_catalogue_wins_over_the_tier_models(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(CatalogAiTool, "TIER_MODELS", {AgentTier.STRONG: "own-model"})

        assert CatalogAiTool().model_for_tier(AgentTier.STRONG) == "opus"

    def test_a_missing_catalogue_in_the_folder_is_refused(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CATALOG_FOLDER", tmp_path)

        with pytest.raises(SECatalogMissing):
            CatalogAiTool().catalog()

    def test_a_broken_catalogue_in_the_folder_is_refused_when_a_model_is_asked_for(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        (tmp_path / "anthropic.yaml").write_text("tiers: [unclosed", encoding="utf-8")
        monkeypatch.setattr(CatalogAiTool, "CATALOG_FOLDER", tmp_path)

        with pytest.raises(SECatalogUnparsable):
            CatalogAiTool().model_for_tier(AgentTier.MID)

    def test_a_tier_missing_from_the_tier_models_is_still_unknown(self, monkeypatch: pytest.MonkeyPatch) -> None:
        tier_models: Dict[AgentTier, str] = {AgentTier.STRONG: "own-model"}
        monkeypatch.setattr(CatalogAiTool, "CATALOG_PROVIDER", None)
        monkeypatch.setattr(CatalogAiTool, "TIER_MODELS", tier_models)

        with pytest.raises(SEAdapterTierUnknown):
            CatalogAiTool().model_for_tier(AgentTier.LIGHT)
