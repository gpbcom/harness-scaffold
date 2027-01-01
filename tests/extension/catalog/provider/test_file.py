from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.catalog.exception import (
    SECatalogError,
    SECatalogInvalid,
    SECatalogMissing,
    SECatalogUnparsable,
    SECatalogUnreadable,
)
from hscaffold.extension.catalog.provider.provider import ProviderCatalogFile
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog


class TestProviderCatalogFile:
    VALID: ClassVar[str] = (
        "provider: acme\n"
        'version: "1"\n'
        "reasoning-kind: effort\n"
        "tiers:\n"
        "  strong: big\n"
        "  mid: medium\n"
        "  light: small\n"
        "reasoning:\n"
        '  low: "low"\n'
        '  medium: "medium"\n'
        '  high: "high"\n'
        "models:\n"
        "- name: big\n"
        "  turn-limit: 40\n"
        "  context-tokens: 200000\n"
        "  input-usd-per-token: 0.000003\n"
        "  output-usd-per-token: not-known\n"
        "- name: medium\n"
        "  turn-limit: not-known\n"
        "  context-tokens: not-known\n"
        "  input-usd-per-token: not-known\n"
        "  output-usd-per-token: not-known\n"
        "- name: small\n"
        "  turn-limit: not-known\n"
        "  context-tokens: not-known\n"
        "  input-usd-per-token: not-known\n"
        "  output-usd-per-token: not-known\n"
    )
    PACKAGED: ClassVar[List[str]] = ["anthropic", "cursor", "google", "openai", "opencode"]
    TIERS: ClassVar[Dict[str, Dict[str, str]]] = {
        "anthropic": {"strong": "opus", "mid": "sonnet", "light": "haiku"},
        "openai": {"strong": "gpt-5-codex", "mid": "gpt-5", "light": "gpt-5-codex-mini"},
        "google": {"strong": "gemini-2.5-pro", "mid": "gemini-2.5-flash", "light": "gemini-2.5-flash-lite"},
        "cursor": {"strong": "default", "mid": "default", "light": "default"},
        "opencode": {"strong": "default", "mid": "default", "light": "default"},
    }
    KINDS: ClassVar[Dict[str, Optional[ReasoningKind]]] = {
        "anthropic": ReasoningKind.EFFORT,
        "openai": ReasoningKind.REASONING_EFFORT,
        "google": ReasoningKind.THINKING_BUDGET,
        "cursor": None,
        "opencode": None,
    }
    LEVELS: ClassVar[Dict[str, Dict[str, str]]] = {
        "anthropic": {"low": "low", "medium": "medium", "high": "high"},
        "openai": {"low": "low", "medium": "medium", "high": "high"},
        "google": {"low": "1024", "medium": "8192", "high": "24576"},
        "cursor": {},
        "opencode": {},
    }

    def write(self, folder: Path, provider: str, text: str) -> None:
        (folder / f"{provider}.yaml").write_text(text, encoding="utf-8")

    def test_path_joins_the_folder_and_the_provider_file_name(self, tmp_path: Path) -> None:
        assert ProviderCatalogFile(tmp_path).path("acme") == tmp_path / "acme.yaml"

    def test_providers_lists_the_sorted_stems(self, tmp_path: Path) -> None:
        for name in ("zeta", "acme", "mid"):
            self.write(tmp_path, name, self.VALID)
        (tmp_path / "notes.txt").write_text("x", encoding="utf-8")
        assert ProviderCatalogFile(tmp_path).providers() == ["acme", "mid", "zeta"]

    def test_providers_of_a_missing_folder_is_empty(self, tmp_path: Path) -> None:
        assert ProviderCatalogFile(tmp_path / "absent").providers() == []

    def test_a_valid_file_is_read_into_a_catalog(self, tmp_path: Path) -> None:
        self.write(tmp_path, "acme", self.VALID)
        catalog = ProviderCatalogFile(tmp_path).read("acme")
        assert isinstance(catalog, ProviderCatalog)
        assert catalog.provider == "acme"
        assert catalog.version == "1"
        assert catalog.reasoning_kind == ReasoningKind.EFFORT
        assert catalog.model_dump()["tiers"] == self.TIERS["anthropic"] | {
            "strong": "big",
            "mid": "medium",
            "light": "small",
        }
        assert catalog.model_dump()["reasoning"] == self.LEVELS["anthropic"]
        assert [entry.name for entry in catalog.models] == ["big", "medium", "small"]

    def test_not_known_figures_are_none(self, tmp_path: Path) -> None:
        self.write(tmp_path, "acme", self.VALID)
        big, medium, _ = ProviderCatalogFile(tmp_path).read("acme").models
        assert big.turn_limit == 40
        assert big.context_tokens == 200000
        assert big.input_usd_per_token == pytest.approx(0.000003)
        assert big.output_usd_per_token is None
        assert medium.turn_limit is None
        assert medium.context_tokens is None
        assert medium.input_usd_per_token is None

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SECatalogMissing):
            ProviderCatalogFile(tmp_path).read("acme")

    @pytest.mark.parametrize("kind", ["folder", "bytes"])
    def test_an_unreadable_file_is_refused(self, tmp_path: Path, kind: str) -> None:
        if kind == "folder":
            (tmp_path / "acme.yaml").mkdir()
        else:
            (tmp_path / "acme.yaml").write_bytes(b"provider: \xff\xfe\xfa\n")
        with pytest.raises(SECatalogUnreadable):
            ProviderCatalogFile(tmp_path).read("acme")

    def test_broken_yaml_is_refused(self, tmp_path: Path) -> None:
        self.write(tmp_path, "acme", "provider: [unclosed\n  tiers: {\n")
        with pytest.raises(SECatalogUnparsable):
            ProviderCatalogFile(tmp_path).read("acme")

    @pytest.mark.parametrize(
        "text",
        [
            "- just\n- a list\n",
            "provider: acme\n",
            VALID.replace("version:", "unknown-key: 1\nversion:"),
            VALID.replace("reasoning-kind: effort", "reasoning-kind: shouting"),
        ],
        ids=["not-a-mapping", "fields-missing", "unknown-key", "bad-reasoning-kind"],
    )
    def test_data_refused_by_the_model_is_refused(self, tmp_path: Path, text: str) -> None:
        self.write(tmp_path, "acme", text)
        with pytest.raises(SECatalogInvalid):
            ProviderCatalogFile(tmp_path).read("acme")

    def test_a_provider_key_different_from_the_file_name_is_refused(self, tmp_path: Path) -> None:
        self.write(tmp_path, "other", self.VALID)
        with pytest.raises(SECatalogInvalid):
            ProviderCatalogFile(tmp_path).read("other")

    @pytest.mark.parametrize("error", [SECatalogInvalid, SECatalogMissing, SECatalogUnparsable, SECatalogUnreadable])
    def test_every_refusal_belongs_to_the_catalog_family(self, error: Type[Exception]) -> None:
        assert issubclass(error, SECatalogError)

    def test_the_packaged_folder_holds_the_five_providers(self) -> None:
        assert ProviderCatalogFile().providers() == self.PACKAGED

    @pytest.mark.parametrize("provider", PACKAGED)
    def test_a_packaged_catalog_has_its_tiers_and_reasoning(self, provider: str) -> None:
        catalog = ProviderCatalogFile().read(provider)
        assert catalog.provider == provider
        assert catalog.version == "1"
        assert catalog.reasoning_kind == self.KINDS[provider]
        assert catalog.model_dump()["tiers"] == self.TIERS[provider]
        assert catalog.model_dump()["reasoning"] == self.LEVELS[provider]

    def test_the_reasoning_levels_of_google_are_budgets(self) -> None:
        catalog = ProviderCatalogFile().read("google")
        assert catalog.reasoning is not None
        assert catalog.reasoning.setting_for(ReasoningLevel.HIGH) == "24576"

    @pytest.mark.parametrize("provider", PACKAGED)
    def test_every_model_of_a_tier_has_an_entry(self, provider: str) -> None:
        catalog = ProviderCatalogFile().read(provider)
        names = [entry.name for entry in catalog.models]
        assert set(names) == set(self.TIERS[provider].values())
        assert len(names) == len(set(names))

    @pytest.mark.parametrize("provider", PACKAGED)
    def test_every_packaged_figure_is_not_known(self, provider: str) -> None:
        for entry in ProviderCatalogFile().read(provider).models:
            assert entry.turn_limit is None
            assert entry.context_tokens is None
            assert entry.input_usd_per_token is None
            assert entry.output_usd_per_token is None

    def test_reading_writes_nothing_to_app_yaml(self) -> None:
        path = ProviderCatalogFile().app_config.path
        before = path.read_bytes()
        for provider in ProviderCatalogFile().providers():
            ProviderCatalogFile().read(provider)
        assert path.read_bytes() == before
