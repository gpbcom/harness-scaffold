from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.managed.exceptions import SETemplateNotFound
from hscaffold.models.ai_adapters.enums import FileKind
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.managed.enums import ManagedFileKind
from hscaffold.modules.lifecycle.upgrades.upgrade_scope_render import ScopeRender
from tests.lifecycle.echo_adapter import EchoAdapter
from tests.lifecycle.fixed_toolset import FixedToolset


class TestScopeRender:
    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "acme-api"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _spec(self, path: str, template: str, kind: FileKind = FileKind.INSTRUCTIONS) -> FileSpec:
        return FileSpec(kind=kind, path=path, template=template, template_version="1.0.0")

    def _render(self, tmp_path: Path, specs: List[FileSpec]) -> ScopeRender:
        templates = tmp_path / "templates"
        templates.mkdir(exist_ok=True)
        (templates / "greeting.tpl").write_text("Hello {{ project.name }}\n", encoding="utf-8")
        (templates / "plain.tpl").write_text("Plain\n", encoding="utf-8")
        root = tmp_path / "scope"
        root.mkdir(exist_ok=True)
        toolset = FixedToolset({"claude-code": EchoAdapter(specs=specs)}, templates)
        return ScopeRender(root, AiToolScope.PROJECT, toolset)

    def test_each_file_is_rendered_with_its_managed_file_fields(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")])
        files, report = render.render(self._config())
        assert len(files) == 1
        managed, content = files[0]
        assert content == b"Hello acme-api\n"
        assert managed.path == "CLAUDE.md"
        assert managed.tool == "claude-code"
        assert managed.kind == ManagedFileKind.INSTRUCTIONS
        assert managed.template == "greeting.tpl"
        assert managed.override is None
        assert report.applied == []

    def test_an_override_is_merged_and_named_in_the_managed_file(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")])
        overrides = tmp_path / "scope" / ".hscaffold" / "overrides"
        overrides.mkdir(parents=True)
        (overrides / "CLAUDE.md").write_bytes(b"mine\n")
        files, report = render.render(self._config())
        managed, content = files[0]
        assert content == b"mine\n"
        assert managed.override == ".hscaffold/overrides/CLAUDE.md"
        assert report.applied == ["CLAUDE.md"]

    def test_the_files_are_sorted_by_path(self, tmp_path: Path) -> None:
        specs = [
            self._spec("zeta.md", "plain.tpl"),
            self._spec("alpha.md", "plain.tpl"),
            self._spec("mid/beta.md", "plain.tpl"),
        ]
        files, _ = self._render(tmp_path, specs).render(self._config())
        assert [managed.path for managed, _ in files] == ["alpha.md", "mid/beta.md", "zeta.md"]

    def test_nothing_is_written_to_the_scope_root(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "greeting.tpl")])
        render.render(self._config())
        assert list((tmp_path / "scope").rglob("*")) == []

    def test_a_missing_template_is_refused(self, tmp_path: Path) -> None:
        render = self._render(tmp_path, [self._spec("CLAUDE.md", "absent.tpl")])
        with pytest.raises(SETemplateNotFound):
            render.render(self._config())
