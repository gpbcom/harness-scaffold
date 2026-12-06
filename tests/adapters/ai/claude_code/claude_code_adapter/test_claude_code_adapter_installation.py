from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapters.ai.claude_code.claude_code_adapter import ClaudeCodeAdapter
from hscaffold.managed.generations.generation import Generation
from hscaffold.managed.manifests.manifest_file import ManifestFile
from hscaffold.managed.templates.template_renderer import TemplateRenderer
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.models.managed.managed_files.managed_file import ManagedFile
from hscaffold.models.managed.manifests.manifest import Manifest


class TestClaudeCodeAdapterInstallation:
    def _install(self, config: HarnessConfig, scope: AiToolScope, project: Path, home: Path) -> Manifest:
        adapter = ClaudeCodeAdapter()
        renderer = TemplateRenderer(adapter.templates())
        batch = []
        for spec in adapter.files(config, scope):
            rendered = renderer.render(spec.template, config)
            managed = ManagedFile(
                path=spec.path,
                tool=adapter.ID,
                kind=ManagedFileKind(spec.kind.value),
                template=spec.template,
                override=None,
            )
            batch.append((managed, rendered.text.encode("utf-8")))
        return Generation(adapter.scope_folder(scope, project, home), scope, "0.1.0").generate(batch)

    def _folders(self, tmp_path: Path) -> Dict[str, Path]:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        return {"project": project, "home": home}

    def _files_under(self, folder: Path) -> List[Path]:
        return sorted(path for path in folder.rglob("*") if path.is_file())

    def _unlisted(self, folder: Path, manifest: Manifest) -> List[Path]:
        listed = {folder / entry.path for entry in manifest.files}
        manifest_folder = folder / ManifestFile.FOLDER_NAME
        return [
            path for path in self._files_under(folder) if path not in listed and manifest_folder not in path.parents
        ]

    def test_project_scope_writes_the_instructions_agents_skills_settings_and_rules(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        folders = self._folders(tmp_path)
        adapter = ClaudeCodeAdapter()
        self._install(harness_config, AiToolScope.PROJECT, folders["project"], folders["home"])
        project = folders["project"]
        assert (project / "CLAUDE.md").is_file()
        assert (project / ".claude" / "settings.json").is_file()
        assert (project / ".claude" / "rules" / "index.md").is_file()
        for name in adapter.AGENT_NAMES:
            assert (project / ".claude" / "agents" / f"{name}.md").is_file()
        for name in adapter.SKILL_NAMES:
            assert (project / ".claude" / "skills" / name / "SKILL.md").is_file()

    def test_project_manifest_lists_exactly_the_files_of_the_scope(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        folders = self._folders(tmp_path)
        manifest = self._install(harness_config, AiToolScope.PROJECT, folders["project"], folders["home"])
        expected = sorted(spec.path for spec in ClaudeCodeAdapter().files(harness_config, AiToolScope.PROJECT))
        assert [entry.path for entry in manifest.files] == expected

    def test_every_project_file_is_in_the_manifest_or_under_its_folder(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        folders = self._folders(tmp_path)
        manifest = self._install(harness_config, AiToolScope.PROJECT, folders["project"], folders["home"])
        assert self._unlisted(folders["project"], manifest) == []

    def test_global_scope_writes_the_agents_and_skills_under_the_home_claude_folder(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        folders = self._folders(tmp_path)
        adapter = ClaudeCodeAdapter()
        self._install(harness_config, AiToolScope.GLOBAL, folders["project"], folders["home"])
        claude = folders["home"] / ".claude"
        for name in adapter.AGENT_NAMES:
            assert (claude / "agents" / f"{name}.md").is_file()
        for name in adapter.SKILL_NAMES:
            assert (claude / "skills" / name / "SKILL.md").is_file()

    def test_global_manifest_lists_exactly_the_files_written(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        folders = self._folders(tmp_path)
        manifest = self._install(harness_config, AiToolScope.GLOBAL, folders["project"], folders["home"])
        claude = folders["home"] / ".claude"
        assert manifest.files
        assert self._unlisted(claude, manifest) == []
        assert all((claude / entry.path).is_file() for entry in manifest.files)

    def test_global_scope_writes_nothing_in_the_project_folder(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        folders = self._folders(tmp_path)
        self._install(harness_config, AiToolScope.GLOBAL, folders["project"], folders["home"])
        assert self._files_under(folders["project"]) == []

    @pytest.mark.parametrize("name", ["CLAUDE.md", "settings.json", "rules", "ci", ".github"])
    def test_global_scope_never_holds_what_belongs_to_one_repository(
        self, harness_config: HarnessConfig, tmp_path: Path, name: str
    ) -> None:
        folders = self._folders(tmp_path)
        self._install(harness_config, AiToolScope.GLOBAL, folders["project"], folders["home"])
        home = folders["home"]
        assert not any(name in path.relative_to(home).parts for path in home.rglob("*"))

    def test_every_global_path_stays_inside_the_home_claude_folder(
        self, harness_config: HarnessConfig, tmp_path: Path
    ) -> None:
        folders = self._folders(tmp_path)
        self._install(harness_config, AiToolScope.GLOBAL, folders["project"], folders["home"])
        claude = (folders["home"] / ".claude").resolve()
        written = self._files_under(folders["home"])
        assert written
        assert all(claude in path.resolve().parents for path in written)

    @pytest.mark.parametrize("scope", [AiToolScope.PROJECT, AiToolScope.GLOBAL])
    def test_installing_the_same_scope_twice_changes_nothing(
        self, harness_config: HarnessConfig, tmp_path: Path, scope: AiToolScope
    ) -> None:
        folders = self._folders(tmp_path)
        first = self._install(harness_config, scope, folders["project"], folders["home"])
        snapshot = {path: path.read_bytes() for path in self._files_under(tmp_path)}
        second = self._install(harness_config, scope, folders["project"], folders["home"])
        assert second == first
        assert {path: path.read_bytes() for path in self._files_under(tmp_path)} == snapshot
