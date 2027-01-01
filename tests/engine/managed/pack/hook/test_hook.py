from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Optional, Set, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.file.settings.settings import SettingsFile
from hscaffold.engine.managed.pack.hook.hook import PackHookRender
from hscaffold.engine.managed.pack.pack import PinnedPacks
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.opencode.opencode import OpenCodeAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.hook.wiring.wiring import HookWiring
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.registry.source.hook.enums import PackHookEvent, PackHookShape
from hscaffold.model.module.rule.hook.enums import HookName
from tests.engine.managed.pack.helpers import HOOK_PACKS, a_config

ALL_HOOKS = [str(hook["name"]) for hooks in HOOK_PACKS.values() for hook in hooks]


class TestPackHookRender:
    def _render(self, project: Path) -> PackHookRender:
        return PackHookRender(PinnedPacks(project))

    def _event(self, adapter: AiToolAdapter, event: PackHookEvent) -> str:
        mapping = adapter.hook_mapping()
        assert mapping is not None
        wiring = mapping.hook_event(PackHookRender.EVENT_HOOKS[event])
        assert isinstance(wiring, HookWiring)
        return wiring.event

    def _surface(self, project: Path, adapter: AiToolAdapter) -> str:
        surface = self._render(project).surface(adapter)
        assert surface is not None
        return surface

    def _timeout(self, adapter: AiToolAdapter, seconds: int) -> Dict[str, int]:
        _, _, key, scale = PackHookRender.SURFACES[adapter.ID]
        assert key is not None
        return {key: seconds * scale}

    def _state_a_time_out(self, monkeypatch: pytest.MonkeyPatch, adapter: AiToolAdapter, scale: int) -> None:
        path, shape, _, _ = PackHookRender.SURFACES[adapter.ID]
        monkeypatch.setitem(PackHookRender.SURFACES, adapter.ID, (path, shape, "stand-in-time-out", scale))

    def _lacked(self, project: Path, adapter: AiToolAdapter) -> Set[str]:
        lacks = self._render(project).lacks(adapter)
        return {name for name in ALL_HOOKS for lack in lacks if name in lack.message}

    def test_the_generic_events_map_to_the_harness_hooks(self) -> None:
        assert PackHookRender.EVENT_HOOKS == {
            PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT,
            PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED,
            PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED,
            PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES,
        }

    def test_the_matcher_constants_are_pinned(self) -> None:
        assert PackHookRender.MATCHER_SEPARATOR == "|"
        assert PackHookRender.EVERY_TOOL == "*"

    @pytest.mark.parametrize("adapter_class", [ClaudeCodeAdapter, CodexAdapter, GeminiAdapter, CursorAdapter])
    def test_the_surface_is_a_file_of_the_tool(self, project: Path, adapter_class: Type[AiToolAdapter]) -> None:
        adapter = adapter_class()
        paths = [spec.path for spec in adapter.files(a_config(adapter.ID), AiToolScope.PROJECT)]

        assert self._surface(project, adapter) in paths

    def test_opencode_has_no_surface(self, project: Path) -> None:
        assert self._render(project).surface(OpenCodeAdapter()) is None

    @pytest.mark.parametrize(("adapter_class", "stand_in_scale"), [(ClaudeCodeAdapter, None), (GeminiAdapter, 1000)])
    def test_pack_hooks_follow_the_harness_entries_of_the_same_event(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        adapter_class: Type[AiToolAdapter],
        stand_in_scale: Optional[int],
    ) -> None:
        adapter = adapter_class()
        if stand_in_scale is not None:
            self._state_a_time_out(monkeypatch, adapter, stand_in_scale)
        before = self._event(adapter, PackHookEvent.BEFORE_TOOL)
        guard: Dict[str, JsonValue] = {
            "matcher": "x",
            "hooks": [{"type": "command", "command": "hscaffold hook guard-git"}],
        }
        text = json.dumps({"model-setting": 1, "hooks": {before: [guard]}}, indent=SettingsFile.INDENT)

        result = self._render(project).apply(adapter, self._surface(project, adapter), text)

        data = json.loads(result)
        shell = PackHookRender.MATCHER_SEPARATOR.join(adapter.TOOL_NAMES[AgentTool.SHELL])
        assert data["model-setting"] == 1
        assert data["hooks"][before] == [
            guard,
            {
                "matcher": PackHookRender.EVERY_TOOL,
                "hooks": [{"type": "command", "command": "make audit", **self._timeout(adapter, 7)}],
            },
            {
                "matcher": shell,
                "hooks": [{"type": "command", "command": "make lint", **self._timeout(adapter, 30)}],
            },
        ]
        assert data["hooks"][self._event(adapter, PackHookEvent.AFTER_EDIT)] == [
            {
                "matcher": PackHookRender.EVERY_TOOL,
                "hooks": [{"type": "command", "command": "make format", **self._timeout(adapter, 5)}],
            }
        ]
        assert f'\n{" " * SettingsFile.INDENT}"hooks"' in result

    def test_a_flat_surface_takes_the_command_and_its_time_out(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        adapter = CursorAdapter()
        self._state_a_time_out(monkeypatch, adapter, 1)
        before = self._event(adapter, PackHookEvent.BEFORE_TOOL)
        guard: Dict[str, JsonValue] = {"command": "hscaffold hook guard-git"}
        text = json.dumps({"version": 1, "hooks": {before: [guard]}})
        assert PackHookRender.SURFACES[adapter.ID][1] == PackHookShape.FLAT

        data = json.loads(self._render(project).apply(adapter, self._surface(project, adapter), text))

        assert data["version"] == 1
        assert data["hooks"][before] == [guard, {"command": "make audit", **self._timeout(adapter, 7)}]
        assert data["hooks"][self._event(adapter, PackHookEvent.AGENT_END)] == [
            {"command": "make test", **self._timeout(adapter, 600)}
        ]
        assert "make lint" not in json.dumps(data)

    def test_another_path_is_returned_unchanged(self, project: Path) -> None:
        text = '{"hooks":{}}'

        assert self._render(project).apply(ClaudeCodeAdapter(), ".mcp.json", text) == text

    def test_a_tool_without_a_surface_leaves_the_text_unchanged(self, project: Path) -> None:
        text = '{"permission":{}}'

        assert self._render(project).apply(OpenCodeAdapter(), "opencode.json", text) == text

    def test_a_project_without_packs_leaves_the_surface_unchanged(self, project: Path, tmp_path: Path) -> None:
        adapter = ClaudeCodeAdapter()
        surface = self._surface(project, adapter)
        empty = tmp_path / "empty"
        empty.mkdir()
        text = '{"hooks":{}}'

        assert self._render(empty).apply(adapter, surface, text) == text
        assert self._render(empty).lacks(adapter) == []

    def test_a_tool_with_every_event_lacks_nothing(self, project: Path) -> None:
        assert self._render(project).lacks(ClaudeCodeAdapter()) == []

    @pytest.mark.parametrize("adapter_class", [OpenCodeAdapter, AntigravityAdapter])
    def test_a_tool_without_hooks_lacks_every_pack_hook(
        self, project: Path, adapter_class: Type[AiToolAdapter]
    ) -> None:
        adapter = adapter_class()

        lacks = self._render(project).lacks(adapter)

        assert len(lacks) == len(ALL_HOOKS)
        assert self._lacked(project, adapter) == set(ALL_HOOKS)
        assert {lack.capability for lack in lacks} == {AdapterCapability.HOOKS}

    @pytest.mark.parametrize(
        ("adapter_class", "lacked"),
        [
            (GeminiAdapter, {"run-tests", "greet-team"}),
            (CursorAdapter, {"lint-check", "greet-team"}),
        ],
    )
    def test_each_hook_not_written_is_one_lack(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        adapter_class: Type[AiToolAdapter],
        lacked: Set[str],
    ) -> None:
        adapter = adapter_class()
        self._state_a_time_out(monkeypatch, adapter, 1)

        lacks = self._render(project).lacks(adapter)

        assert len(lacks) == len(lacked)
        assert self._lacked(project, adapter) == lacked

    @pytest.mark.parametrize("adapter_class", [GeminiAdapter, CursorAdapter])
    def test_a_surface_that_states_no_time_out_takes_no_pack_hook(
        self, project: Path, adapter_class: Type[AiToolAdapter]
    ) -> None:
        adapter = adapter_class()
        text = '{"hooks":{}}'

        lacks = self._render(project).lacks(adapter)

        assert PackHookRender.SURFACES[adapter.ID][2] is None
        assert self._render(project).apply(adapter, self._surface(project, adapter), text) == text
        assert len(lacks) == len(ALL_HOOKS)
        assert self._lacked(project, adapter) == set(ALL_HOOKS)
        assert {lack.capability for lack in lacks} == {AdapterCapability.HOOKS}

    def test_an_event_the_mapping_lacks_is_a_lack(self, project: Path) -> None:
        assert {"run-tests", "greet-team"} <= self._lacked(project, CodexAdapter())

    def test_a_lack_names_the_pack_the_hook_and_the_tool(self, project: Path) -> None:
        adapter = OpenCodeAdapter()

        messages: List[str] = [lack.message for lack in self._render(project).lacks(adapter)]

        audit = next(message for message in messages if "audit-changes" in message)
        assert "audit" in audit.replace("audit-changes", "")
        assert adapter.ID in audit.lower() or adapter.DISPLAY_NAME in audit
        lint = next(message for message in messages if "lint-check" in message)
        assert "quality" in lint
