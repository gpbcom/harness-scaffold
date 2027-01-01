from __future__ import annotations

# Standard library imports
import json
import tomllib
from pathlib import Path
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.pack.hook.hook import PackHookRender
from hscaffold.engine.managed.pack.pack import PinnedPacks
from hscaffold.engine.managed.pack.server.server import PackServerRender
from hscaffold.engine.managed.pack.skill.skill import PackSkillRender
from hscaffold.engine.managed.render.render import AdapterFileRender
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from tests.engine.managed.pack.helpers import a_config, a_project

ADAPTERS = [ClaudeCodeAdapter, CodexAdapter, GeminiAdapter, CursorAdapter, AntigravityAdapter, OpenCodeAdapter]


class TestAdapterFileRenderPacks:
    def _spec(self, render: AdapterFileRender, adapter: AiToolAdapter, path: str) -> FileSpec:
        specs = render.files(adapter, a_config(adapter.ID), AiToolScope.PROJECT)
        return next(spec for spec in specs if spec.path == path)

    def _rendered(self, project: Path, adapter: AiToolAdapter, path: str) -> str:
        render = AdapterFileRender(project)
        spec = self._spec(render, adapter, path)
        return render.render(adapter, spec, adapter.templates(), a_config(adapter.ID))

    @pytest.mark.parametrize("adapter_class", ADAPTERS)
    def test_the_files_add_the_pack_skills_and_mcp_files_each_path_once(
        self, tmp_path: Path, adapter_class: Type[AiToolAdapter]
    ) -> None:
        project = a_project(tmp_path)
        adapter = adapter_class()
        config = a_config(adapter.ID)
        packs = PinnedPacks(project)

        specs = AdapterFileRender(project).files(adapter, config, AiToolScope.PROJECT)

        paths = [spec.path for spec in specs]
        assert len(paths) == len(set(paths))
        assert {spec.path for spec in adapter.files(config, AiToolScope.PROJECT)} <= set(paths)
        assert {spec.path for spec in PackSkillRender(packs).files(adapter, AiToolScope.PROJECT)} <= set(paths)
        assert set(PackServerRender(packs).paths(adapter, AiToolScope.PROJECT)) <= set(paths)

    def test_a_pack_skill_is_written_from_its_pack(self, tmp_path: Path) -> None:
        project = a_project(tmp_path)
        adapter = ClaudeCodeAdapter()
        render = AdapterFileRender(project)
        path = adapter.target_path(FileKind.SKILL, "deploy-service", AiToolScope.PROJECT)
        spec = self._spec(render, adapter, path)

        text = render.render(adapter, spec, [], a_config(adapter.ID))

        source = PackSkillRender(PinnedPacks(project)).text(spec)
        assert source is not None
        assert text == adapter.finish_file(spec, source)

    def test_the_hook_surface_passes_through_the_pack_hooks(self, tmp_path: Path) -> None:
        text = self._rendered(a_project(tmp_path), ClaudeCodeAdapter(), ".claude/settings.json")

        commands = [hook["command"] for entry in json.loads(text)["hooks"]["PreToolUse"] for hook in entry["hooks"]]
        assert commands[-2:] == ["make audit", "make lint"]
        assert len(commands) > 2

    def test_a_json_mcp_file_passes_through_the_pack_servers(self, tmp_path: Path) -> None:
        text = self._rendered(a_project(tmp_path), ClaudeCodeAdapter(), ".mcp.json")

        assert {"docs-search", "web-index"} <= set(json.loads(text)["mcpServers"])

    def test_a_toml_mcp_file_passes_through_the_pack_servers(self, tmp_path: Path) -> None:
        text = self._rendered(a_project(tmp_path), CodexAdapter(), ".codex/config.toml")

        servers = tomllib.loads(text)["mcp_servers"]
        assert servers["docs-search"]["enabled_tools"] == ["search", "fetch"]

    def test_a_pack_server_spec_starts_from_an_empty_document(self, tmp_path: Path) -> None:
        adapter = ClaudeCodeAdapter()
        spec = FileSpec(
            kind=FileKind.PERMISSIONS, path=".mcp.json", template="pack-server/.mcp.json", template_version="1"
        )

        text = AdapterFileRender(a_project(tmp_path)).render(adapter, spec, [], a_config(adapter.ID))

        assert set(json.loads(text)["mcpServers"]) == {"docs-search", "web-index"}

    @pytest.mark.parametrize("adapter_class", ADAPTERS)
    def test_the_lacks_are_those_of_the_pack_hooks(self, tmp_path: Path, adapter_class: Type[AiToolAdapter]) -> None:
        project = a_project(tmp_path)
        adapter = adapter_class()

        lacks = AdapterFileRender(project).lacks(adapter)

        assert lacks == PackHookRender(PinnedPacks(project)).lacks(adapter)
