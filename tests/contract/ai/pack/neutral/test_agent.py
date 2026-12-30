from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.agent.pack.pack import AgentPackFile
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTool
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender


class TestAgent:
    def _adapter(self, adapter_id: str) -> AiToolAdapter:
        return Registry().get(RegistryKind.AI_TOOL, adapter_id)()

    def _config(self, adapter_id: str, scope: AiToolScope) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": adapter_id, "scope": scope.value}],
        }
        return HarnessConfigFile().validate(data)

    def _kind(self, template: str) -> AgentKind:
        return AgentKind(template.rsplit("/", 1)[1])

    def _renderings(self, adapter_id: str, root: Path) -> List[Tuple[AgentKind, str, str]]:
        adapter = self._adapter(adapter_id)
        found: List[Tuple[AgentKind, str, str]] = []
        for scope in adapter.scopes():
            specs = adapter.agent_files(scope.name)
            if not specs:
                continue
            scope_root = root / scope.name.value
            scope_root.mkdir()
            files, _ = ScopeRender(scope_root, scope.name).render(self._config(adapter_id, scope.name))
            texts = {managed.path: content.decode("utf-8") for managed, content in files}
            found.extend((self._kind(spec.template), spec.path, texts[spec.path]) for spec in specs)
        return found

    def _fields_and_body(self, path: str, text: str) -> Tuple[Dict[str, JsonValue], str]:
        if path.endswith(".toml"):
            data = tomllib.loads(text)
            return data, str(data["developer_instructions"])
        assert text.startswith("---\n"), f"{path} has no front matter."
        front_matter, body = text[len("---\n") :].split("\n---\n", 1)
        return yaml.safe_load(front_matter), body

    def _listed_tools(self, value: JsonValue) -> List[str]:
        if isinstance(value, str):
            return [name.strip() for name in value.split(",") if name.strip()]
        assert isinstance(value, list), "The file holds no tool list."
        return [str(name) for name in value]

    def _mapped_tools(self, adapter: AiToolAdapter, tools: List[AgentTool]) -> List[str]:
        return list(dict.fromkeys(name for tool in tools for name in adapter.TOOL_NAMES[tool]))

    def _definition(self, kind: AgentKind) -> AgentDefinition:
        definition = AgentPackFile().read().agent(kind)
        assert definition is not None, f"The default pack has no {kind.value}."
        return definition

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_every_agent_file_of_an_adapter_comes_from_agent_files_with_a_template_of_its_kind(
        self, adapter_id: str
    ) -> None:
        adapter = self._adapter(adapter_id)
        kinds = AgentPackFile().read().kinds

        for scope in adapter.scopes():
            listed = adapter.files(self._config(adapter_id, scope.name), scope.name)
            agents = adapter.agent_files(scope.name)
            rendered = AdapterCapability.AGENTS in adapter.CAPABILITIES and FileKind.AGENT in scope.kinds

            assert sorted(spec.path for spec in listed if spec.kind is FileKind.AGENT) == sorted(
                spec.path for spec in agents
            )
            assert {spec.template for spec in agents} == {
                f"{adapter.AGENT_TEMPLATE_PREFIX}/{kind.value}" for kind in kinds if rendered
            }

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_an_agent_file_holds_the_description_of_its_kind(self, tmp_path: Path, adapter_id: str) -> None:
        renderings = self._renderings(adapter_id, tmp_path)
        if not renderings:
            pytest.skip(f"The {adapter_id} adapter renders no agent file.")

        for kind, path, text in renderings:
            fields, _ = self._fields_and_body(path, text)

            assert fields.get("description") == self._definition(kind).description, path

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_an_agent_file_holds_the_model_of_its_tier_or_the_adapter_reports_the_lack(
        self, tmp_path: Path, adapter_id: str
    ) -> None:
        adapter = self._adapter(adapter_id)
        renderings = self._renderings(adapter_id, tmp_path)

        if AdapterCapability.TIERS not in adapter.CAPABILITIES:
            assert AdapterCapability.TIERS in {lack.capability for lack in adapter.lacks()}
            return
        for kind, path, text in renderings:
            fields, _ = self._fields_and_body(path, text)

            if adapter_id == "opencode":
                assert "model" not in fields, path
            else:
                assert fields.get("model") == adapter.model_for_tier(self._definition(kind).tier), path

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_an_agent_file_lists_the_mapped_tools_or_the_adapter_reports_the_lack(
        self, tmp_path: Path, adapter_id: str
    ) -> None:
        adapter = self._adapter(adapter_id)
        renderings = self._renderings(adapter_id, tmp_path)

        if AdapterCapability.TOOL_LIMITS not in adapter.CAPABILITIES:
            assert AdapterCapability.TOOL_LIMITS in {lack.capability for lack in adapter.lacks()}
            return
        for kind, path, text in renderings:
            fields, _ = self._fields_and_body(path, text)

            assert self._listed_tools(fields.get("tools")) == self._mapped_tools(
                adapter, self._definition(kind).tools
            ), path

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_the_planner_and_the_reviewer_list_only_reading_and_searching_tools(
        self, tmp_path: Path, adapter_id: str
    ) -> None:
        adapter = self._adapter(adapter_id)
        if AdapterCapability.TOOL_LIMITS not in adapter.CAPABILITIES:
            pytest.skip(f"The {adapter_id} adapter has no tool list per agent.")
        reading = set(self._mapped_tools(adapter, [AgentTool.READ, AgentTool.SEARCH]))

        renderings = [
            rendering
            for rendering in self._renderings(adapter_id, tmp_path)
            if rendering[0] in AgentDefinition.READ_ONLY_KINDS
        ]

        assert {kind for kind, _, _ in renderings} == AgentDefinition.READ_ONLY_KINDS
        for _, path, text in renderings:
            fields, _body = self._fields_and_body(path, text)
            listed = self._listed_tools(fields.get("tools"))

            assert listed, path
            assert set(listed) <= reading, path

    @pytest.mark.parametrize("adapter_id", Registry().names(RegistryKind.AI_TOOL))
    def test_an_agent_file_holds_the_instructions_of_its_kind_and_no_placeholder_body(
        self, tmp_path: Path, adapter_id: str
    ) -> None:
        renderings = self._renderings(adapter_id, tmp_path)
        if not renderings:
            pytest.skip(f"The {adapter_id} adapter renders no agent file.")

        for kind, path, text in renderings:
            _, body = self._fields_and_body(path, text)

            assert self._definition(kind).instructions.strip() in body, path
            assert "placeholder instructions" not in body.casefold(), path
            assert "instructions of this agent come with" not in body.casefold(), path
