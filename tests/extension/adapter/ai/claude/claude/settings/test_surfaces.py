from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.managed.manifest.manifest import Manifest


class TestClaudeCodeAdapterSurfaces:
    SURFACES = (
        "CLAUDE.md",
        ".claude/rules/",
        ".claude/agents/",
        ".claude/skills/",
        ".claude/settings.json",
        ".mcp.json",
        ".claude/ci/settings.json",
    )

    def _covers(self, paths: List[str], surface: str) -> bool:
        return any(path == surface or (surface.endswith("/") and path.startswith(surface)) for path in paths)

    @pytest.mark.parametrize("surface", SURFACES)
    def test_the_project_files_cover_each_surface_of_the_tool(
        self, adapter: ClaudeCodeAdapter, project_config: HarnessConfig, surface: str
    ) -> None:
        paths = [spec.path for spec in adapter.files(project_config, AiToolScope.PROJECT)]

        assert self._covers(paths, surface)

    @pytest.mark.parametrize("surface", SURFACES)
    def test_the_manifest_lists_each_surface_after_a_generation(
        self, generate_project: Callable[[bool], Manifest], surface: str
    ) -> None:
        paths = [entry.path for entry in generate_project(False).files]

        assert self._covers(paths, surface)

    def test_a_forbidden_push_is_denied_and_guarded(self, harness_settings: Dict[str, JsonValue]) -> None:
        permissions = harness_settings["permissions"]
        hooks = harness_settings["hooks"]
        assert isinstance(permissions, dict)
        assert isinstance(hooks, dict)
        assert "Bash(git push:*)" in permissions["deny"]  # type: ignore[operator]
        pre_tool_use = hooks["PreToolUse"]
        assert isinstance(pre_tool_use, list)
        guards = [
            entry
            for entry in pre_tool_use
            if isinstance(entry, dict)
            and entry["matcher"] == "Bash"
            and {"type": "command", "command": "hscaffold hook guard-git", "timeout": 10, "onFailure": "block"}
            in entry["hooks"]  # type: ignore[operator]
        ]
        assert len(guards) == 1
        assert {
            "type": "command",
            "command": "hscaffold hook guard-confirm",
            "timeout": 10,
            "onFailure": "block",
        } in guards[0]["hooks"]  # type: ignore[operator]

    def test_no_ci_or_settings_file_is_listed_at_the_global_scope(
        self, adapter: ClaudeCodeAdapter, project_config: HarnessConfig
    ) -> None:
        paths = [spec.path for spec in adapter.files(project_config, AiToolScope.GLOBAL)]

        assert not any("settings" in path or path.endswith(".mcp.json") or "ci/" in path for path in paths)

    def test_the_generated_project_holds_every_surface_on_disk(
        self, project_root: Path, generate_project: Callable[[bool], Manifest]
    ) -> None:
        manifest = generate_project(False)

        assert all((project_root / entry.path).is_file() for entry in manifest.files)
