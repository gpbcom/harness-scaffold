from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Dict, List, Set, Tuple, Type

import pytest
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.pack.check.check import WorkflowPackCheck
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender


class TestAgentPackRendering:
    def _adapter(self, adapter_id: str) -> AiToolAdapter:
        return Registry().get(RegistryKind.AI_TOOL, adapter_id)()

    def _tool_names(self) -> List[str]:
        generic = {tool.value.casefold() for tool in AgentTool}
        registry = Registry()
        names: Set[str] = set()
        for adapter_id in registry.names(RegistryKind.AI_TOOL):
            adapter_type: Type[AiToolAdapter] = registry.get(RegistryKind.AI_TOOL, adapter_id)
            for values in adapter_type.TOOL_NAMES.values():
                names.update(name for name in values if name.casefold() not in generic)
        return sorted(names)

    def _renderings(self, adapter_id: str, root: Path) -> List[Tuple[AiToolScope, str, str]]:
        adapter = self._adapter(adapter_id)
        found: List[Tuple[AiToolScope, str, str]] = []
        for spec in adapter.scopes():
            data: Dict[str, JsonValue] = {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": adapter_id, "scope": spec.name.value}],
            }
            config = HarnessConfigFile().validate(data)
            agents = [file.path for file in adapter.files(config, spec.name) if file.kind is FileKind.AGENT]
            if not agents:
                continue
            scope_root = root / spec.name.value
            scope_root.mkdir()
            files, _ = ScopeRender(scope_root, spec.name).render(config)
            texts = {managed.path: content.decode("utf-8") for managed, content in files}
            found.extend((spec.name, path, texts[path]) for path in agents)
        return found

    def _neutral_text(self, path: str, text: str) -> str:
        if path.endswith(".toml"):
            return str(tomllib.loads(text)["developer_instructions"])
        if text.startswith("---\n"):
            return text.split("\n---\n", 1)[1]
        return text

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_the_agent_pack_of_an_adapter_names_no_provider_tool_or_model(
        self, tmp_path: Path, adapter_id: str
    ) -> None:
        renderings = self._renderings(adapter_id, tmp_path)
        if not renderings:
            pytest.skip(f"The {adapter_id} adapter renders no agent file.")
        check = WorkflowPackCheck()

        named = [
            f"{adapter_id}: {path} at the {scope.value} scope names {finding.word} on line {finding.line}"
            for scope, path, text in renderings
            for finding in check.findings(path, self._neutral_text(path, text))
        ]

        assert named == []

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_the_agent_pack_of_an_adapter_holds_no_tool_name_of_any_tool(self, tmp_path: Path, adapter_id: str) -> None:
        renderings = self._renderings(adapter_id, tmp_path)
        if not renderings:
            pytest.skip(f"The {adapter_id} adapter renders no agent file.")
        tool_names = self._tool_names()

        named = [
            f"{adapter_id}: {path} at the {scope.value} scope holds the tool name {name}"
            for scope, path, text in renderings
            for name in tool_names
            if re.search(rf"(?<![^\W_]){re.escape(name)}(?![^\W_])", self._neutral_text(path, text))
        ]

        assert named == []
