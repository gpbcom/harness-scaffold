from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestCodexAdapterSurfaces:
    SURFACES = (
        ("AGENTS.md", ""),
        (".codex/agents/", ".toml"),
        (".agents/skills/", ""),
        (".codex/config.toml", ""),
        (".codex/rules/", ".rules"),
        (".codex/hooks.json", ""),
    )
    FOLDERS = [".codex"]
    KEY_MANAGED = [".codex/config.toml"]
    GLOBAL_DECLARED = False

    def _config(self) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "codex", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    def _paths(self) -> List[str]:
        return [spec.path for spec in CodexAdapter().files(self._config(), AiToolScope.PROJECT)]

    def _template_file(self, template: str) -> Path:
        return next(found.path for found in CodexAdapter().templates() if found.id == template)

    def _template_text(self, path: str) -> str:
        adapter = CodexAdapter()
        spec = next(spec for spec in adapter.files(self._config(), AiToolScope.PROJECT) if spec.path == path)
        return self._template_file(spec.template).read_text(encoding="utf-8")

    def _content(self, template: str) -> bytes:
        if not template.startswith("agent/"):
            return self._template_file(template).read_bytes()
        adapter = CodexAdapter()
        agent = adapter.agent_pack().agent(AgentKind(template.removeprefix("agent/")))
        assert agent is not None
        return adapter.render_agent(agent).encode("utf-8")

    def _generate(self, project: Path) -> Manifest:
        adapter = CodexAdapter()
        batch: List[Tuple[ManagedFile, bytes]] = []
        for spec in adapter.files(self._config(), AiToolScope.PROJECT):
            managed = ManagedFile(
                path=spec.path,
                tool="codex",
                kind=ManagedFileKind(spec.kind.value),
                template=spec.template,
                override=None,
            )
            batch.append((managed, self._content(spec.template)))
        return Generation(project, AiToolScope.PROJECT, "0.0.0").generate(batch)

    def _covers(self, paths: List[str], surface: Tuple[str, str]) -> bool:
        path, suffix = surface
        if path.endswith("/"):
            return any(found.startswith(path) and found.endswith(suffix) for found in paths)
        return path in paths

    def _commands(self, hooks: JsonValue) -> List[str]:
        found: List[str] = []
        if isinstance(hooks, dict):
            for key, value in hooks.items():
                if key == "command" and isinstance(value, str):
                    found.append(value)
                else:
                    found.extend(self._commands(value))
        elif isinstance(hooks, list):
            for item in hooks:
                found.extend(self._commands(item))
        return found

    @pytest.mark.parametrize("surface", SURFACES)
    def test_the_project_files_cover_each_surface_of_the_tool(self, surface: Tuple[str, str]) -> None:
        assert self._covers(self._paths(), surface)

    @pytest.mark.parametrize("surface", SURFACES)
    def test_the_manifest_lists_each_surface_after_a_generation(self, tmp_path: Path, surface: Tuple[str, str]) -> None:
        manifest = self._generate(tmp_path)
        listed = [path for path in self._paths() if manifest.is_managed(path)]

        assert self._covers(listed, surface)

    def test_every_project_file_is_managed_after_a_generation(self, tmp_path: Path) -> None:
        manifest = self._generate(tmp_path)

        assert all(manifest.is_managed(path) for path in self._paths())

    def test_a_forbidden_push_is_refused_by_the_rules_or_the_guard_hook(self) -> None:
        rules = self._template_text(".codex/rules/hscaffold.rules")
        hooks = json.loads(self._template_text(".codex/hooks.json"))
        guarded = any(command.startswith("hscaffold hook guard") for command in self._commands(hooks))
        forbidden = 'pattern = ["git", "push"], decision = "forbidden"' in rules

        assert forbidden or guarded

    def test_the_tool_folders_are_declared_at_project_scope(self) -> None:
        assert CodexAdapter().tool_folders(AiToolScope.PROJECT) == self.FOLDERS

    def test_no_folder_exception_is_declared_at_project_scope(self) -> None:
        assert CodexAdapter().folder_exceptions(AiToolScope.PROJECT) == []

    def test_the_key_managed_paths_are_declared_at_project_scope(self) -> None:
        assert CodexAdapter().key_managed_paths(AiToolScope.PROJECT) == self.KEY_MANAGED

    @pytest.mark.parametrize("name", ["tool_folders", "folder_exceptions", "key_managed_paths"])
    def test_the_global_scope_is_empty_or_refused_as_the_adapter_declares(self, name: str) -> None:
        method = getattr(CodexAdapter(), name)
        if self.GLOBAL_DECLARED:
            assert method(AiToolScope.GLOBAL) == []
        else:
            with pytest.raises(SEAdapterScopeUnsupported):
                method(AiToolScope.GLOBAL)

    def test_no_folder_exception_is_a_listed_file(self) -> None:
        exceptions = CodexAdapter().folder_exceptions(AiToolScope.PROJECT)

        assert not set(exceptions) & set(self._paths())

    def test_every_key_managed_path_is_a_listed_file(self) -> None:
        assert set(CodexAdapter().key_managed_paths(AiToolScope.PROJECT)) <= set(self._paths())
