from __future__ import annotations

# Standard library imports
import inspect
import json
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue, TypeAdapter

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestAntigravityAdapterSurfaces:
    SURFACES = (
        ("AGENTS.md", ""),
        (".agents/rules/", ""),
        (".agents/rules.json", ""),
        (".agents/agents/", ""),
        (".agents/skills/", ""),
        (".agents/hooks.json", ""),
    )
    FOLDERS = [".agents"]
    KEY_MANAGED = [".agents/mcp_config.json"]
    GLOBAL_DECLARED = True

    def _config(self) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "antigravity", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    def _paths(self) -> List[str]:
        return [spec.path for spec in AntigravityAdapter().files(self._config(), AiToolScope.PROJECT)]

    def _template_file(self, template: str) -> Path:
        folder = AppConfigFile().templates_of(Path(inspect.getfile(AntigravityAdapter)))
        catalogue = TypeAdapter(Dict[str, List[Dict[str, JsonValue]]]).validate_python(
            AppConfigFile().section("adapter", "ai", "antigravity", "templates")
        )["templates"]
        paths = {str(entry["id"]): folder / str(entry["file"]) for entry in catalogue}
        paths.update({found.id: found.path for found in AntigravityAdapter().templates()})
        return paths[template]

    def _content(self, template: str) -> bytes:
        owner, _, name = template.partition("/")
        adapter = AntigravityAdapter()
        if owner != adapter.AGENT_TEMPLATE_PREFIX:
            return self._template_file(template).read_bytes()
        agent = adapter.agent_pack().agent(AgentKind(name))
        assert agent is not None
        return adapter.render_agent(agent).encode("utf-8")

    def _template_text(self, path: str) -> str:
        adapter = AntigravityAdapter()
        spec = next(spec for spec in adapter.files(self._config(), AiToolScope.PROJECT) if spec.path == path)
        return self._template_file(spec.template).read_text(encoding="utf-8")

    def _generate(self, project: Path) -> Manifest:
        adapter = AntigravityAdapter()
        batch: List[Tuple[ManagedFile, bytes]] = []
        for spec in adapter.files(self._config(), AiToolScope.PROJECT):
            managed = ManagedFile(
                path=spec.path,
                tool="antigravity",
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

    def test_a_forbidden_push_is_refused_by_the_guard_hook(self) -> None:
        hooks = json.loads(self._template_text(".agents/hooks.json"))

        assert any(command.startswith("hscaffold hook guard") for command in self._commands(hooks))

    def test_the_mcp_file_is_listed_under_the_agents_folder(self) -> None:
        specs = AntigravityAdapter().files(self._config(), AiToolScope.PROJECT)
        paths = [spec.path for spec in specs if spec.template == "antigravity-mcp-config"]

        assert len(paths) == 1
        assert paths[0].startswith(".agents/")

    def test_the_tool_folders_are_declared_at_project_scope(self) -> None:
        assert AntigravityAdapter().tool_folders(AiToolScope.PROJECT) == self.FOLDERS

    def test_no_folder_exception_is_declared_at_project_scope(self) -> None:
        assert AntigravityAdapter().folder_exceptions(AiToolScope.PROJECT) == []

    def test_the_key_managed_paths_are_declared_at_project_scope(self) -> None:
        assert AntigravityAdapter().key_managed_paths(AiToolScope.PROJECT) == self.KEY_MANAGED

    @pytest.mark.parametrize("name", ["tool_folders", "folder_exceptions", "key_managed_paths"])
    def test_the_global_scope_is_empty_or_refused_as_the_adapter_declares(self, name: str) -> None:
        method = getattr(AntigravityAdapter(), name)
        if self.GLOBAL_DECLARED:
            assert method(AiToolScope.GLOBAL) == []
        else:
            with pytest.raises(SEAdapterScopeUnsupported):
                method(AiToolScope.GLOBAL)

    def test_no_folder_exception_is_a_listed_file(self) -> None:
        exceptions = AntigravityAdapter().folder_exceptions(AiToolScope.PROJECT)

        assert not set(exceptions) & set(self._paths())

    def test_every_key_managed_path_is_a_listed_file(self) -> None:
        assert set(AntigravityAdapter().key_managed_paths(AiToolScope.PROJECT)) <= set(self._paths())
