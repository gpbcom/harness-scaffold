from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
from pydantic import JsonValue, TypeAdapter

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.extension.adapter.ai.cursor import cursor
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.engine.managed.file.file import ManagedFile


class TestCursorTemplatesGeneration:
    def _renderer(self) -> TemplateRenderer:
        folder = AppConfigFile().templates_of(Path(cursor.__file__))
        data = TypeAdapter(Dict[str, List[Dict[str, JsonValue]]]).validate_python(
            AppConfigFile().section("adapter", "ai", "cursor", "templates")
        )
        return TemplateRenderer(
            [
                Template(id=str(entry["id"]), version="1", path=folder / str(entry["file"]))
                for entry in data["templates"]
            ]
            + CursorAdapter().command_templates()
        )

    def _batch(self, config: HarnessConfig) -> List[Tuple[ManagedFile, bytes]]:
        renderer = self._renderer()
        batch: List[Tuple[ManagedFile, bytes]] = []
        for spec in CursorAdapter().files(config, AiToolScope.PROJECT):
            text = renderer.render(spec.template, config).text
            managed = ManagedFile(
                path=spec.path,
                tool="cursor",
                kind=ManagedFileKind(spec.kind.value),
                template=spec.template,
                override=None,
            )
            batch.append((managed, text.encode("utf-8")))
        return batch

    def test_the_17_files_and_the_command_skills_are_written_and_listed_in_the_manifest(
        self, tmp_path: Path, harness_config: HarnessConfig
    ) -> None:
        batch = self._batch(harness_config)
        manifest = Generation(tmp_path, AiToolScope.PROJECT, "0.1.0").generate(batch)
        paths = [file.path for file, _content in batch]
        assert len(paths) == 17 + len(CursorAdapter().command_files(AiToolScope.PROJECT))
        for path in paths:
            assert (tmp_path / path).is_file()
            assert manifest.is_managed(path) is True
        assert (tmp_path / "AGENTS.md").is_file()
        assert (tmp_path / ".cursor").is_dir()
        assert (tmp_path / ".grok").is_dir()
        written = ManifestFile().read(tmp_path)
        assert written is not None
        assert sorted(entry.path for entry in written.files) == sorted(paths)
