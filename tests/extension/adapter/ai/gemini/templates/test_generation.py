from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

from pydantic import JsonValue, TypeAdapter

from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.adapter.ai.gemini import gemini
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec


class TestTemplateGeneration:
    FOLDER = AppConfigFile().templates_of(Path(gemini.__file__))

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "gemini", "scope": "project"}],
            }
        )

    def _templates(self) -> List[Template]:
        data = AppConfigFile().section("adapter", "ai", "gemini", "templates")
        assert isinstance(data, dict)
        entries = TypeAdapter(List[Dict[str, JsonValue]]).validate_python(data["templates"])
        own = [Template(id=str(e["id"]), version=str(e["version"]), path=self.FOLDER / str(e["file"])) for e in entries]
        return own + GeminiAdapter().command_templates()

    def _generate(self, scope_root: Path, scope: AiToolScope) -> Tuple[Manifest, List[FileSpec]]:
        config = self._config()
        specs = GeminiAdapter().files(config, scope)
        renderer = TemplateRenderer(self._templates())
        batch = []
        for spec in specs:
            managed = ManagedFile(
                path=spec.path,
                tool="gemini",
                kind=ManagedFileKind(spec.kind.value),
                template=spec.template,
                override=None,
            )
            batch.append((managed, renderer.render(spec.template, config).text.encode("utf-8")))
        return Generation(scope_root, scope, "0.1.0").generate(batch), specs

    def test_the_project_scope_writes_every_file_and_its_manifest(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        manifest, specs = self._generate(root, AiToolScope.PROJECT)
        paths = [spec.path for spec in specs]
        assert len(paths) == 9 + len(GeminiAdapter().command_files(AiToolScope.PROJECT))
        assert all((root / path).is_file() for path in paths)
        assert (root / "GEMINI.md").is_file()
        assert (root / ".gemini" / "settings.json").is_file()
        assert sorted(entry.path for entry in manifest.files) == sorted(paths)
        read = ManifestFile().read(root)
        assert read is not None
        assert sorted(entry.path for entry in read.files) == sorted(paths)

    def test_the_global_scope_writes_every_file_below_the_gemini_folder(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        root = home / ".gemini"
        manifest, specs = self._generate(root, AiToolScope.GLOBAL)
        paths = [spec.path for spec in specs]
        assert sorted(paths) == sorted(
            [
                "GEMINI.md",
                "agents/planner.md",
                "agents/implementer.md",
                "skills/hscaffold/SKILL.md",
                "skills/interview/SKILL.md",
                "skills/rule-add/SKILL.md",
                "commands/ticket-plan.toml",
                "commands/ticket-run.toml",
            ]
            + [spec.path for spec in GeminiAdapter().command_files(AiToolScope.GLOBAL)]
        )
        assert all((root / path).is_file() for path in paths)
        assert sorted(entry.path for entry in manifest.files) == sorted(paths)

    def test_the_global_scope_holds_no_settings_file_nor_hook_nor_permissions(self, tmp_path: Path) -> None:
        home = tmp_path / "home"
        manifest, _ = self._generate(home / ".gemini", AiToolScope.GLOBAL)
        assert list(home.rglob("settings.json")) == []
        assert not {entry.kind for entry in manifest.files} & {ManagedFileKind.HOOK, ManagedFileKind.PERMISSIONS}

    def test_generating_the_project_twice_changes_nothing(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        first, _ = self._generate(root, AiToolScope.PROJECT)
        second, _ = self._generate(root, AiToolScope.PROJECT)
        assert second == first
