from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, TypeAdapter

# First-party imports
from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.exception import SETemplateVariableMissing
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.adapter.ai.opencode import opencode
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.extension.catalog.provider.provider import ProviderCatalogFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender


class TestOpenCodeTemplateCatalog:
    FOLDER = AppConfigFile().templates_of(Path(opencode.__file__))

    def _entries(self) -> List[Dict[str, JsonValue]]:
        data = AppConfigFile().section("adapter", "ai", "opencode", "templates")
        assert isinstance(data, dict)
        return TypeAdapter(List[Dict[str, JsonValue]]).validate_python(data["templates"])

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "opencode", "scope": "project"}],
            }
        )

    def _templates(self) -> List[Template]:
        return [
            Template(id=str(entry["id"]), version=str(entry["version"]), path=self.FOLDER / str(entry["file"]))
            for entry in self._entries()
        ]

    def _render(self, template_id: str) -> str:
        return TemplateRenderer(self._templates()).render(template_id, self._config()).text

    def _keys(self, node: JsonValue) -> List[str]:
        if isinstance(node, dict):
            return list(node) + [key for child in node.values() for key in self._keys(child)]
        if isinstance(node, list):
            return [key for child in node for key in self._keys(child)]
        return []

    def test_the_catalog_has_one_entry_per_template_row_in_order(self) -> None:
        rows = [
            (kind.value, name, template_id, repository_only)
            for kind, name, template_id, repository_only in OpenCodeAdapter.TEMPLATES
        ]
        found = [(e["kind"], e["name"], e["id"], e["repository-only"]) for e in self._entries()]
        assert found == rows

    def test_every_entry_has_the_template_version(self) -> None:
        assert all(str(e["version"]) == OpenCodeAdapter.TEMPLATE_VERSION for e in self._entries())

    def test_global_is_a_scope_only_of_the_global_kinds_that_are_not_repository_only(self) -> None:
        global_kinds = {kind.value for kind in OpenCodeAdapter.GLOBAL_KINDS}
        for entry in self._entries():
            expected = entry["kind"] in global_kinds and not entry["repository-only"]
            scopes = entry["scopes"]
            assert isinstance(scopes, list)
            assert ("global" in scopes) is expected

    def test_every_file_the_catalog_names_exists(self) -> None:
        assert all((self.FOLDER / str(e["file"])).is_file() for e in self._entries())

    def test_every_template_renders_with_a_minimal_configuration(self) -> None:
        renderer = TemplateRenderer(self._templates())
        for template in self._templates():
            try:
                assert renderer.render(template.id, self._config()).text
            except SETemplateVariableMissing as error:
                pytest.fail(f"{template.id} needs a variable: {error}")

    def test_the_permissions_deny_every_forbidden_action_in_the_shell(self) -> None:
        settings = json.loads(self._render("opencode-permissions"))
        assert isinstance(settings, dict)
        bash = settings["permission"]["bash"]
        for action in OpenCodeAdapter.FORBIDDEN_ACTIONS:
            assert bash[f"{action}*"] == "deny"

    def test_the_permissions_name_no_credential_provider_or_model(self) -> None:
        text = self._render("opencode-permissions")
        assert {"apiKey", "provider", "model"}.isdisjoint(self._keys(json.loads(text)))
        assert "{env:" not in text
        assert "{file:" not in text

    @pytest.mark.parametrize("kind", AgentPackFile().read().kinds, ids=lambda kind: kind.value)
    def test_an_agent_is_a_described_subagent_that_names_no_model(self, kind: AgentKind, tmp_path: Path) -> None:
        files, _ = ScopeRender(tmp_path, AiToolScope.PROJECT).render(self._config())
        texts = {managed.path: content.decode("utf-8") for managed, content in files}
        text = texts[f".opencode/agent/{kind.value}.md"]

        assert text.startswith("---\n")
        meta = yaml.safe_load(text.split("---\n", 2)[1])
        assert isinstance(meta["description"], str)
        assert meta["description"].strip()
        assert meta["mode"] == "subagent"
        assert "model" not in meta

    def test_the_model_catalog_maps_every_tier_to_the_default_model(self) -> None:
        catalog = ProviderCatalogFile().read("opencode")
        assert catalog.model_dump()["tiers"] == {tier: "default" for tier in AgentTier}

    def test_the_model_catalog_has_no_reasoning_setting(self) -> None:
        catalog = ProviderCatalogFile().read("opencode")
        assert catalog.reasoning_kind is None
        assert not catalog.reasoning

    def test_the_model_catalog_has_one_default_model_with_no_known_figure(self) -> None:
        catalog = ProviderCatalogFile().read("opencode")
        assert [entry.name for entry in catalog.models] == ["default"]
        entry = catalog.models[0]
        assert entry.turn_limit is None
        assert entry.context_tokens is None
        assert entry.input_usd_per_token is None
        assert entry.output_usd_per_token is None
