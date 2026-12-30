from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
from pydantic import JsonValue, TypeAdapter

# First-party imports
import hscaffold.extension.adapter.ai.antigravity.antigravity as adapter_module
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.adapter.ai.antigravity.antigravity import AntigravityAdapter
from hscaffold.extension.adapter.ai.antigravity.rule.check import AntigravityRuleCheck
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestTemplateGeneration:
    def _config(self, scope: str) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "antigravity", "scope": scope}],
            }
        )

    def _generate(self, folder: Path, scope: AiToolScope) -> Tuple[Manifest, List[FileSpec]]:
        config = self._config(scope.value)
        templates_folder = AppConfigFile().templates_of(Path(adapter_module.__file__))
        catalogue = TypeAdapter(Dict[str, List[Dict[str, JsonValue]]]).validate_python(
            AppConfigFile().section("adapter", "ai", "antigravity", "templates")
        )["templates"]
        renderer = TemplateRenderer(
            [
                Template(id=str(entry["id"]), version=str(entry["version"]), path=templates_folder / str(entry["file"]))
                for entry in catalogue
            ]
            + AntigravityAdapter().templates()
        )
        specs = AntigravityAdapter().files(config, scope)
        batch = []
        for spec in specs:
            managed = ManagedFile(
                path=spec.path,
                tool="antigravity",
                kind=ManagedFileKind(spec.kind.value),
                template=spec.template,
            )
            batch.append((managed, self._text(renderer, spec, config).encode("utf-8")))
        folder.mkdir(parents=True, exist_ok=True)
        return Generation(folder, scope, "0.1.0").generate(batch), specs

    def _text(self, renderer: TemplateRenderer, spec: FileSpec, config: HarnessConfig) -> str:
        adapter = AntigravityAdapter()
        owner, _, name = spec.template.partition("/")
        if owner != adapter.AGENT_TEMPLATE_PREFIX:
            return adapter.finish_file(spec, renderer.render(spec.template, config).text)
        agent = adapter.agent_pack().agent(AgentKind(name))
        assert agent is not None
        return adapter.render_agent(agent)

    def _expected_count(self, scope: AiToolScope, own: int) -> int:
        adapter = AntigravityAdapter()
        neutral = len(adapter.agent_files(scope)) + len(adapter.skill_files(scope))
        return own + neutral + len(adapter.command_files(scope))

    def _global_root(self, tmp_path: Path) -> Path:
        return tmp_path / "home" / ".gemini" / "config"

    def test_the_project_generation_writes_every_file(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        _manifest, specs = self._generate(project, AiToolScope.PROJECT)
        assert len(specs) == self._expected_count(AiToolScope.PROJECT, 5)
        for spec in specs:
            assert (project / spec.path).is_file()

    def test_the_project_manifest_lists_every_path(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        manifest, specs = self._generate(project, AiToolScope.PROJECT)
        for spec in specs:
            assert manifest.is_managed(spec.path)
        read = ManifestFile().read(project)
        assert read is not None
        assert sorted(entry.path for entry in read.files) == sorted(spec.path for spec in specs)

    def test_the_generated_project_has_no_rule_the_cli_would_drop(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        self._generate(project, AiToolScope.PROJECT)
        assert AntigravityRuleCheck().unread_rules(project) == []

    def test_a_rule_with_front_matter_is_named_by_the_rule_check(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        self._generate(project, AiToolScope.PROJECT)
        extra = project / ".agents" / "rules" / "extra.md"
        extra.write_text("---\ntrigger: always\n---\nBody.\n", encoding="utf-8")
        assert AntigravityRuleCheck().unread_rules(project) == [".agents/rules/extra.md"]

    def test_the_global_generation_writes_every_file_in_the_scope_root(self, tmp_path: Path) -> None:
        root = self._global_root(tmp_path)
        manifest, specs = self._generate(root, AiToolScope.GLOBAL)
        assert len(specs) == self._expected_count(AiToolScope.GLOBAL, 1)
        for spec in specs:
            assert (root / spec.path).is_file()
            assert manifest.is_managed(spec.path)
        read = ManifestFile().read(root)
        assert read is not None
        assert sorted(entry.path for entry in read.files) == sorted(spec.path for spec in specs)

    def test_no_global_file_belongs_to_one_repository(self, tmp_path: Path) -> None:
        _manifest, specs = self._generate(self._global_root(tmp_path), AiToolScope.GLOBAL)
        assert not any(spec.repository_only for spec in specs)
        assert not any(spec.kind in (FileKind.RULE, FileKind.HOOK) for spec in specs)
        assert not any(spec.path.endswith("mcp_config.json") for spec in specs)

    def test_the_global_scope_holds_no_rule_hook_or_mcp_config(self, tmp_path: Path) -> None:
        root = self._global_root(tmp_path)
        self._generate(root, AiToolScope.GLOBAL)
        names = {path.name for path in root.rglob("*") if path.is_file()}
        assert not {"hooks.json", "mcp_config.json", "mcp-config.json", "rules.json"} & names
        assert not any(path.name == "rules" for path in root.rglob("*"))

    def test_the_global_generation_leaves_the_cli_folder_and_the_rest_of_home_alone(self, tmp_path: Path) -> None:
        root = self._global_root(tmp_path)
        self._generate(root, AiToolScope.GLOBAL)
        home = tmp_path / "home"
        assert not (home / ".gemini" / "antigravity-cli").exists()
        for path in home.rglob("*"):
            assert path == root or root in path.parents or path in root.parents
