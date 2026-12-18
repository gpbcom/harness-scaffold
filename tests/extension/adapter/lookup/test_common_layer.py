from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.exception import SERegistryUnknownNameError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.enums import RegistryKind


class TestCommonLayerLookup:
    def _config(self, tools: List[JsonValue]) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": tools,
            }
        )

    def _tools(self, *ids: str, scope: str = "project") -> List[JsonValue]:
        return [{"id": tool, "scope": scope} for tool in ids]

    def _common(self, found: List[AiToolAdapter]) -> AgentsMdAdapter:
        common = [adapter for adapter in found if isinstance(adapter, AgentsMdAdapter)]
        assert len(common) == 1
        return common[0]

    def _paths(self, adapter: AiToolAdapter, config: HarnessConfig) -> List[str]:
        return [spec.path for spec in adapter.files(config, AiToolScope.PROJECT)]

    def test_the_common_layer_is_given_without_asking_the_registry(self, tmp_path: Path) -> None:
        registry = Registry(paths=[str(tmp_path)])
        config = self._config(self._tools("agents-md"))
        found = AdapterLookup(registry=registry).ai_tools(config, AiToolScope.PROJECT, None)
        assert len(found) == 1
        assert isinstance(found[0], AgentsMdAdapter)

    def test_a_real_tool_is_still_refused_by_an_empty_registry(self, tmp_path: Path) -> None:
        registry = Registry(paths=[str(tmp_path)])
        config = self._config(self._tools("claude-code"))
        with pytest.raises(SERegistryUnknownNameError):
            AdapterLookup(registry=registry).ai_tools(config, AiToolScope.PROJECT, None)

    def test_the_registry_does_not_list_the_common_layer(self) -> None:
        assert "agents-md" not in Registry().names(RegistryKind.AI_TOOL)

    def test_the_adapters_stay_in_the_order_of_the_configuration(self) -> None:
        config = self._config(self._tools("gemini", "agents-md", "claude-code"))
        found = AdapterLookup().ai_tools(config, AiToolScope.PROJECT, None)
        assert [adapter.ID for adapter in found] == ["gemini", "agents-md", "claude-code"]

    @pytest.mark.parametrize("order", [("codex", "agents-md"), ("agents-md", "codex")])
    def test_the_common_layer_leaves_every_path_codex_writes(self, order: Tuple[str, str]) -> None:
        config = self._config(self._tools(*order))
        found = AdapterLookup().ai_tools(config, AiToolScope.PROJECT, None)
        common = self._common(found)
        codex = next(adapter for adapter in found if adapter.ID == "codex")
        written = set(self._paths(codex, config))
        assert "AGENTS.md" in written
        assert written.isdisjoint(self._paths(common, config))

    @pytest.mark.parametrize("chosen", [None, AiToolScope.PROJECT])
    def test_a_tool_at_the_global_scope_only_leaves_agents_md_to_the_common_layer(
        self, chosen: Optional[AiToolScope]
    ) -> None:
        config = self._config([{"id": "antigravity", "scope": "global"}, {"id": "agents-md", "scope": "project"}])
        found = AdapterLookup().ai_tools(config, AiToolScope.PROJECT, chosen)
        assert "AGENTS.md" in self._paths(self._common(found), config)

    def test_a_configuration_without_the_common_layer_gives_the_same_adapters_as_before(self) -> None:
        config = self._config(self._tools("claude-code", "codex"))
        found = AdapterLookup().ai_tools(config, AiToolScope.PROJECT, None)
        assert [adapter.ID for adapter in found] == ["claude-code", "codex"]
        assert not any(isinstance(adapter, AgentsMdAdapter) for adapter in found)
